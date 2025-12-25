"""
@FileName：models.py
@Description：
@Author：Hekunming
@Time：2025/12/22 20:34
@python-version: 
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin

# 创建db实例，在app.py中初始化
db = SQLAlchemy()


class User(UserMixin, db.Model):
    """用户表 - 存储医院用户和管理员"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='hospital')  # 'admin' 或 'hospital'
    hospital_name = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.now)
    is_active = db.Column(db.Boolean, default=True)

    # 关联患者的医院ID
    patients = db.relationship('Patient', backref='hospital', lazy=True)

    def set_password(self, password):
        """设置密码哈希"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)

    def is_admin(self):
        """检查是否是管理员"""
        return self.role == 'admin'

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'username': self.username,
            'role': self.role,
            'hospital_name': self.hospital_name,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }


class Patient(db.Model):
    """患者数据表"""
    __tablename__ = 'patients'

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.String(50), unique=True, nullable=False)

    # 医院关联 - 新增字段
    hospital_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    hospital_name = db.Column(db.String(100))  # 冗余存储医院名称，方便查询

    # 明文字段（可选存储，用于调试或展示）
    age = db.Column(db.Integer)
    bmi = db.Column(db.Float)
    blood_pressure_systolic = db.Column(db.Integer)
    blood_pressure_diastolic = db.Column(db.Integer)
    blood_sugar = db.Column(db.Float)
    cholesterol = db.Column(db.Integer)
    has_diabetes = db.Column(db.Integer, default=0)
    treatment_cost = db.Column(db.Integer)

    # 加密字段（实际存储）
    encrypted_age = db.Column(db.Text)
    encrypted_bmi = db.Column(db.Text)
    encrypted_blood_pressure_systolic = db.Column(db.Text)
    encrypted_blood_pressure_diastolic = db.Column(db.Text)
    encrypted_blood_sugar = db.Column(db.Text)
    encrypted_cholesterol = db.Column(db.Text)
    encrypted_has_diabetes = db.Column(db.Text)
    encrypted_treatment_cost = db.Column(db.Text)

    # 其他字段
    created_at = db.Column(db.DateTime, default=datetime.now)
    is_encrypted = db.Column(db.Boolean, default=True)  # 标记是否已加密
    uploaded_by = db.Column(db.String(80))  # 上传者用户名

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'hospital_id': self.hospital_id,
            'hospital_name': self.hospital_name,
            'age': self.age,
            'bmi': self.bmi,
            'blood_pressure_systolic': self.blood_pressure_systolic,
            'blood_pressure_diastolic': self.blood_pressure_diastolic,
            'blood_sugar': self.blood_sugar,
            'cholesterol': self.cholesterol,
            'has_diabetes': self.has_diabetes,
            'treatment_cost': self.treatment_cost,
            'uploaded_by': self.uploaded_by,
            'is_encrypted': self.is_encrypted,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }

    def to_encrypted_dict(self):
        """转换为加密数据字典"""
        return {
            'patient_id': self.patient_id,
            'encrypted_age': self.encrypted_age,
            'encrypted_bmi': self.encrypted_bmi,
            'encrypted_blood_pressure_systolic': self.encrypted_blood_pressure_systolic,
            'encrypted_blood_pressure_diastolic': self.encrypted_blood_pressure_diastolic,
            'encrypted_blood_sugar': self.encrypted_blood_sugar,
            'encrypted_cholesterol': self.encrypted_cholesterol,
            'encrypted_has_diabetes': self.encrypted_has_diabetes,
            'encrypted_treatment_cost': self.encrypted_treatment_cost,
        }