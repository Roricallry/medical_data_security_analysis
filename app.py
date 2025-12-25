"""
@FileName：app.py.py
@Description：
@Author：Hekunming
@Time：2025/12/22 20:27
@python-version: 
"""
from flask import Flask, render_template, request, jsonify, session, flash, redirect, url_for
from flask_login import login_user, logout_user, login_required, current_user
from models import db, Patient, User
from config import Config
from login_manager import login_manager
import json
import re

# 导入核心模块
from medical_core.paillier_engine import PaillierEncryption
from medical_core.medical_models import MedicalRecord, EncryptedMedicalRecord
from medical_core.medical_stats import MedicalStatistics

from key_manager import KeyManager  # 密钥管理

# 创建Flask应用
app = Flask(__name__)
app.secret_key = 'medsecure-stats-secret-key-2025'

# 加载配置
app.config.from_object(Config)

# 初始化数据库
db.init_app(app)

# 初始化登录管理器
login_manager.init_app(app)

# 创建数据库表和默认管理员
with app.app_context():
    db.create_all()
    print("数据库表已创建")

    # 创建默认管理员账户（如果不存在）
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            role='admin',
            hospital_name='系统管理员'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("✅ 默认管理员账户已创建")

# 全局变量
crypto_system = None
stats_engine = None
public_key = None
private_key = None
_system_initialized = False
key_manager = None


def init_system():
    """初始化加密系统和统计引擎"""
    global crypto_system, stats_engine, public_key, private_key, _system_initialized, key_manager

    if _system_initialized:
        return public_key, private_key

    print("🔐 初始化加密系统...")
    try:
        key_manager = KeyManager()

        # 尝试从文件加载密钥
        public_key, private_key = key_manager.load_keys()

        if public_key is None or private_key is None:
            print("📝 未找到现有密钥，生成新密钥...")
            crypto_system = PaillierEncryption(key_size=512)
            public_key, private_key = crypto_system.generate_keys()

            # 保存新密钥
            if key_manager.save_keys(public_key, private_key):
                print("✅ 新密钥已生成并保存")
            else:
                print("⚠️  密钥保存失败，但系统仍可运行")
        else:
            crypto_system = PaillierEncryption(key_size=512)
            # 设置已加载的密钥
            crypto_system.public_key = public_key
            crypto_system.private_key = private_key
            print("✅ 使用已保存的密钥")

        stats_engine = MedicalStatistics(crypto_system)
        _system_initialized = True
        print("✅ 加密系统初始化完成")

    except Exception as e:
        print(f"❌ 加密系统初始化失败: {e}")
        raise

    return public_key, private_key


@app.route('/login', methods=['GET', 'POST'])
def login():
    """用户登录"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            if not user.is_active:
                flash('账户已被禁用，请联系管理员', 'error')
                return render_template('login.html')

            login_user(user)
            flash(f'欢迎回来，{user.hospital_name or user.username}', 'success')

            # 重定向到原始请求的页面或首页
            next_page = request.args.get('next')
            return redirect(next_page or url_for('index'))
        else:
            flash('用户名或密码错误', 'error')

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    """用户登出"""
    logout_user()
    flash('您已成功登出', 'info')
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
@login_required
def register():
    """注册新医院用户（仅管理员可访问）"""
    if not current_user.is_admin():
        flash('只有管理员可以注册新用户', 'error')
        return redirect(url_for('index'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        hospital_name = request.form.get('hospital_name')
        confirm_password = request.form.get('confirm_password')

        # 验证输入
        if not username or not password or not hospital_name:
            flash('请填写所有必填字段', 'error')
            return render_template('register.html')

        if password != confirm_password:
            flash('两次输入的密码不一致', 'error')
            return render_template('register.html')

        # 检查用户名是否已存在
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('用户名已存在', 'error')
            return render_template('register.html')

        # 创建新用户
        new_user = User(
            username=username,
            role='hospital',
            hospital_name=hospital_name
        )
        new_user.set_password(password)

        try:
            db.session.add(new_user)
            db.session.commit()
            flash(f'成功注册医院用户: {hospital_name}', 'success')
            return redirect(url_for('manage_users'))
        except Exception as e:
            db.session.rollback()
            flash(f'注册失败: {str(e)}', 'error')

    return render_template('register.html')


@app.route('/manage-users')
@login_required
def manage_users():
    """用户管理页面（仅管理员可访问）"""
    if not current_user.is_admin():
        flash('权限不足', 'error')
        return redirect(url_for('index'))

    users = User.query.all()
    return render_template('manage_users.html', users=users)


@app.route('/api/toggle-user/<int:user_id>', methods=['POST'])
@login_required
def toggle_user(user_id):
    """启用/禁用用户（仅管理员可访问）"""
    if not current_user.is_admin():
        return jsonify({'success': False, 'error': '权限不足'}), 403

    user = User.query.get(user_id)
    if not user:
        return jsonify({'success': False, 'error': '用户不存在'}), 404

    # 不能禁用自己
    if user.id == current_user.id:
        return jsonify({'success': False, 'error': '不能禁用自己'}), 400

    user.is_active = not user.is_active
    db.session.commit()

    action = '启用' if user.is_active else '禁用'
    return jsonify({
        'success': True,
        'message': f'已{action}用户 {user.username}',
        'is_active': user.is_active
    })


@app.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    """修改密码"""
    if request.method == 'POST':
        old_password = request.form.get('old_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')

        if not current_user.check_password(old_password):
            flash('原密码错误', 'error')
            return render_template('change_password.html')

        if new_password == old_password:
            flash('新密码不能与原密码相同', 'error')
            return render_template('change_password.html')

        if new_password != confirm_password:
            flash('两次输入的新密码不一致', 'error')
            return render_template('change_password.html')

        # 密码强度验证函数
        def validate_password_strength(password):
            """验证密码强度"""
            if len(password) < 8:
                return False, '密码长度至少为8个字符'

            if not re.search(r'[A-Z]', password):
                return False, '密码必须包含至少一个大写字母'

            if not re.search(r'[a-z]', password):
                return False, '密码必须包含至少一个小写字母'

            if not re.search(r'\d', password):
                return False, '密码必须包含至少一个数字'

            if not re.search(r'[!@#$%^&*]', password):
                return False, '密码必须包含至少一个特殊字符 (!@#$%^&*)'

            if current_user.username.lower() in password.lower():
                return False, '密码不能包含用户名'

            common_passwords = [
                'password', '123456', 'qwerty', 'admin', 'welcome',
                'password123', '12345678', '123456789', '123123'
            ]
            if password.lower() in common_passwords:
                return False, '密码过于常见，请使用更复杂的密码'

            return True, '密码强度合格'

        import re
        is_valid, message = validate_password_strength(new_password)
        if not is_valid:
            flash(f'密码强度不足: {message}', 'error')
            return render_template('change_password.html')

        try:
            current_user.set_password(new_password)
            db.session.commit()
            flash('密码修改成功！请使用新密码重新登录', 'success')

            # 密码修改后自动登出，要求重新登录
            logout_user()
            return redirect(url_for('login'))

        except Exception as e:
            db.session.rollback()
            flash(f'密码修改失败: {str(e)}', 'error')
            return render_template('change_password.html')

    return render_template('change_password.html')


@app.route('/')
def index():
    """首页"""
    ensure_system_initialized()

    # 获取数据库统计（医院用户只能看到自己的数据）
    if current_user.is_authenticated and not current_user.is_admin():
        patient_count = Patient.query.filter_by(hospital_id=current_user.id).count()
    else:
        patient_count = Patient.query.count()

    return render_template('index.html', patient_count=patient_count)


@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload_data():
    """数据上传页面 - 加密后保存到数据库"""
    ensure_system_initialized()

    # 检查医院用户是否被禁用
    if not current_user.is_active:
        flash('您的账户已被禁用，无法上传数据', 'error')
        return redirect(url_for('index'))

    if request.method == 'POST':
        try:
            records = []

            if 'file' in request.files and request.files['file'].filename:
                # 文件上传处理
                file = request.files['file']
                if file.filename.endswith('.json'):
                    data = json.load(file)
                    records = data.get('records', [])
                else:
                    flash('只支持JSON格式文件', 'error')
                    return render_template('upload.html')
            else:
                # 表单数据上传
                # 检查是单个患者还是批量上传
                if 'patient_id' in request.form and request.form['patient_id']:
                    # 单个患者上传
                    record = {
                        'patient_id': request.form['patient_id'],
                        'age': int(request.form.get('age', 0)),
                        'bmi': float(request.form.get('bmi', 0)),
                        'blood_pressure_systolic': int(request.form.get('blood_pressure_systolic', 0)),
                        'blood_pressure_diastolic': int(request.form.get('blood_pressure_diastolic', 0)),
                        'blood_sugar': float(request.form.get('blood_sugar', 0)),
                        'cholesterol': int(request.form.get('cholesterol', 0)),
                        'has_diabetes': int(request.form.get('has_diabetes', 0)),
                        'treatment_cost': float(request.form.get('treatment_cost', 0))
                    }
                    records = [record]
                else:
                    # 生成示例数据
                    num_records = int(request.form.get('num_records', 10))
                    records = []
                    for i in range(num_records):
                        record = MedicalRecord(f"patient_{current_user.id}_{i}")
                        record.generate_random()
                        records.append(record.to_dict())

            # 保存到数据库（加密存储）
            saved_count = 0
            for record_data in records:
                try:
                    # 检查是否已存在相同patient_id
                    existing = Patient.query.filter_by(patient_id=record_data['patient_id']).first()
                    if existing:
                        flash(f"患者 {record_data['patient_id']} 已存在，跳过", 'warning')
                        continue

                    # 创建MedicalRecord对象并加密
                    medical_record = MedicalRecord(record_data['patient_id'])
                    medical_record.age = record_data['age']
                    medical_record.bmi = record_data['bmi']
                    medical_record.blood_pressure_systolic = record_data.get('blood_pressure_systolic', 0)
                    medical_record.blood_pressure_diastolic = record_data.get('blood_pressure_diastolic', 0)
                    medical_record.blood_sugar = record_data.get('blood_sugar', 0)
                    medical_record.cholesterol = record_data.get('cholesterol', 0)
                    medical_record.has_diabetes = record_data.get('has_diabetes', 0)
                    medical_record.treatment_cost = record_data.get('treatment_cost', 0)

                    # 加密数据
                    encrypted_record = EncryptedMedicalRecord(medical_record)
                    encrypted_record.encrypt_fields(medical_record, crypto_system, public_key)

                    # 创建数据库记录（同时存储明文和加密数据，明文可选）
                    patient = Patient(
                        patient_id=record_data['patient_id'],
                        # 医院关联字段
                        hospital_id=current_user.id,
                        hospital_name=current_user.hospital_name,
                        # 明文字段
                        age=record_data['age'],
                        bmi=record_data['bmi'],
                        blood_pressure_systolic=record_data.get('blood_pressure_systolic'),
                        blood_pressure_diastolic=record_data.get('blood_pressure_diastolic'),
                        blood_sugar=record_data.get('blood_sugar'),
                        cholesterol=record_data.get('cholesterol'),
                        has_diabetes=record_data.get('has_diabetes', 0),
                        treatment_cost=record_data.get('treatment_cost'),
                        # 加密字段（必须存储）
                        encrypted_age=str(encrypted_record.encrypted_age),
                        encrypted_bmi=str(encrypted_record.encrypted_bmi),
                        encrypted_blood_pressure_systolic=str(encrypted_record.encrypted_blood_pressure_systolic),
                        encrypted_blood_pressure_diastolic=str(encrypted_record.encrypted_blood_pressure_diastolic),
                        encrypted_blood_sugar=str(encrypted_record.encrypted_blood_sugar),
                        encrypted_cholesterol=str(encrypted_record.encrypted_cholesterol),
                        encrypted_has_diabetes=str(encrypted_record.encrypted_has_diabetes),
                        encrypted_treatment_cost=str(encrypted_record.encrypted_treatment_cost),
                        is_encrypted=True,
                        uploaded_by=current_user.username
                    )

                    db.session.add(patient)
                    saved_count += 1

                except Exception as e:
                    flash(f"保存患者 {record_data.get('patient_id', '未知')} 失败: {str(e)}", 'error')
                    import traceback
                    print(f"详细错误: {traceback.format_exc()}")
                    continue

            db.session.commit()

            flash(f'成功加密并保存 {saved_count} 条患者记录到数据库', 'success')
            return render_template('upload.html',
                                   record_count=saved_count,
                                   show_results=True)

        except Exception as e:
            db.session.rollback()
            flash(f'数据处理错误: {str(e)}', 'error')
            import traceback
            print(f"错误详情: {traceback.format_exc()}")
            return render_template('upload.html')

    return render_template('upload.html')


@app.route('/statistics')
@login_required
def show_statistics():
    """显示统计分析结果 - 从数据库读取加密数据"""
    ensure_system_initialized()

    # 从数据库读取患者数据（医院用户只能看到自己的）
    if current_user.is_admin():
        db_patients = Patient.query.all()
    else:
        db_patients = Patient.query.filter_by(hospital_id=current_user.id).all()

    if not db_patients:
        flash('数据库中没有患者数据，请先上传数据', 'warning')
        return redirect('/upload')

    try:
        # 直接从数据库构建EncryptedMedicalRecord对象
        encrypted_records = []
        for db_patient in db_patients:
            if not db_patient.is_encrypted:
                flash(f"患者 {db_patient.patient_id} 数据未加密，跳过", 'warning')
                continue

            # 创建加密记录对象
            encrypted_record = EncryptedMedicalRecord()
            encrypted_record.patient_id_hash = hash(db_patient.patient_id)
            encrypted_record.encrypted_age = int(db_patient.encrypted_age) if db_patient.encrypted_age else None
            encrypted_record.encrypted_bmi = int(db_patient.encrypted_bmi) if db_patient.encrypted_bmi else None
            encrypted_record.encrypted_blood_pressure_systolic = int(
                db_patient.encrypted_blood_pressure_systolic) if db_patient.encrypted_blood_pressure_systolic else None
            encrypted_record.encrypted_blood_pressure_diastolic = int(
                db_patient.encrypted_blood_pressure_diastolic) if db_patient.encrypted_blood_pressure_diastolic else None
            encrypted_record.encrypted_blood_sugar = int(
                db_patient.encrypted_blood_sugar) if db_patient.encrypted_blood_sugar else None
            encrypted_record.encrypted_cholesterol = int(
                db_patient.encrypted_cholesterol) if db_patient.encrypted_cholesterol else None
            encrypted_record.encrypted_has_diabetes = int(
                db_patient.encrypted_has_diabetes) if db_patient.encrypted_has_diabetes else None
            encrypted_record.encrypted_treatment_cost = int(
                db_patient.encrypted_treatment_cost) if db_patient.encrypted_treatment_cost else None

            encrypted_records.append(encrypted_record)

        # 计算各种统计指标
        age_stats = stats_engine.calculate_age_statistics(encrypted_records)
        bmi_stats = stats_engine.calculate_bmi_statistics(encrypted_records)
        diabetes_stats = stats_engine.calculate_disease_prevalence(encrypted_records, 'has_diabetes')
        bp_stats = stats_engine.calculate_blood_pressure_statistics(encrypted_records)
        cost_stats = stats_engine.calculate_treatment_cost_analysis(encrypted_records)
        risk_stats = stats_engine.risk_factor_analysis(encrypted_records, 'has_diabetes')

        statistics = {
            'age': age_stats,
            'bmi': bmi_stats,
            'diabetes': diabetes_stats,
            'blood_pressure': bp_stats,
            'costs': cost_stats,
            'risk_factors': risk_stats
        }

        return render_template('statistics.html',
                               statistics=statistics,
                               record_count=len(db_patients))

    except Exception as e:
        flash(f'统计计算错误: {str(e)}', 'error')
        import traceback
        print(f"统计计算错误详情: {traceback.format_exc()}")
        return redirect('/upload')


@app.route('/comprehensive-report')
@login_required
def comprehensive_report():
    """生成综合报告 - 从数据库读取数据"""
    ensure_system_initialized()

    # 从数据库读取患者数据（医院用户只能看到自己的）
    if current_user.is_admin():
        db_patients = Patient.query.all()
    else:
        db_patients = Patient.query.filter_by(hospital_id=current_user.id).all()

    if not db_patients:
        flash('数据库中没有患者数据，请先上传数据', 'warning')
        return redirect('/upload')

    try:
        # 将数据库数据转换为MedicalRecord对象并加密
        medical_records = []
        for db_patient in db_patients:
            record = MedicalRecord(db_patient.patient_id)
            record.age = db_patient.age
            record.bmi = db_patient.bmi
            record.blood_pressure_systolic = db_patient.blood_pressure_systolic
            record.blood_pressure_diastolic = db_patient.blood_pressure_diastolic
            record.blood_sugar = db_patient.blood_sugar
            record.cholesterol = db_patient.cholesterol
            record.has_diabetes = db_patient.has_diabetes
            record.treatment_cost = db_patient.treatment_cost
            medical_records.append(record)

        encrypted_records = []
        for record in medical_records:
            encrypted_record = EncryptedMedicalRecord(record)
            encrypted_record.encrypt_fields(record, crypto_system, public_key)
            encrypted_records.append(encrypted_record)

        report = stats_engine.comprehensive_health_report(encrypted_records)
        return render_template('report.html',
                               report=report,
                               patient_count=len(db_patients))

    except Exception as e:
        flash(f'生成报告错误: {str(e)}', 'error')
        import traceback
        print(f"报告生成错误详情: {traceback.format_exc()}")
        return redirect('/upload')



@app.route('/key-management')
@login_required
def key_management():
    """密钥管理页面"""
    if not current_user.is_admin():
        flash('只有管理员可以管理密钥', 'error')
        return redirect(url_for('index'))

    ensure_system_initialized()

    key_info = key_manager.get_key_info() if key_manager else {}
    key_exists = key_manager.key_exists() if key_manager else False

    return render_template('key_management.html',
                           key_info=key_info,
                           key_exists=key_exists)


@app.route('/patients')
@login_required
def list_patients():
    """查看患者列表"""
    # 医院用户只能看到自己的患者
    if current_user.is_admin():
        patients = Patient.query.order_by(Patient.created_at.desc()).all()
    else:
        patients = Patient.query.filter_by(hospital_id=current_user.id).order_by(Patient.created_at.desc()).all()

    return render_template('patients.html', patients=patients)


def ensure_system_initialized():
    """确保系统已初始化"""
    if not _system_initialized:
        init_system()


# 修改app.run部分
if __name__ == '__main__':
    print("启动医疗数据安全分析系统...")
    # 在应用启动时初始化系统
    with app.app_context():
        init_system()
        db.create_all()
    print("请访问 http://localhost:5000")
    print("默认管理员账号: admin / admin123")
    app.run(debug=True, host='0.0.0.0', port=5000)