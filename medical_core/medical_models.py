# medical_models.py
import random
from typing import Dict, Any

class MedicalRecord:
    """医疗记录数据模型"""

    def __init__(self, patient_id: str = None):
        self.patient_id = patient_id or f"patient_{random.randint(10000, 99999)}"
        self.age = 0
        self.bmi = 0.0
        self.blood_pressure_systolic = 0
        self.blood_pressure_diastolic = 0
        self.blood_sugar = 0.0
        self.cholesterol = 0
        self.has_diabetes = 0
        self.treatment_cost = 0

    def generate_random(self):
        """生成随机医疗记录"""
        self.age = random.randint(18, 90)
        self.bmi = round(random.uniform(18.0, 35.0), 1)
        self.blood_pressure_systolic = random.randint(100, 160)
        self.blood_pressure_diastolic = random.randint(60, 100)
        self.blood_sugar = round(random.uniform(4.0, 12.0), 1)
        self.cholesterol = random.randint(150, 300)

        # 更合理的糖尿病判断逻辑
        diabetes_risk = 0
        if self.blood_sugar > 7.0:
            diabetes_risk += 30
        if self.bmi > 28:
            diabetes_risk += 20
        if self.age > 50:
            diabetes_risk += 20

        # 使用概率而不是确定性的判断
        self.has_diabetes = 1 if random.randint(1, 100) <= min(diabetes_risk, 25) else 0

        self.treatment_cost = random.randint(1000, 50000)

        return self

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'patient_id': self.patient_id,
            'age': self.age,
            'bmi': self.bmi,
            'blood_pressure_systolic': self.blood_pressure_systolic,
            'blood_pressure_diastolic': self.blood_pressure_diastolic,
            'blood_sugar': self.blood_sugar,
            'cholesterol': self.cholesterol,
            'has_diabetes': self.has_diabetes,
            'treatment_cost': self.treatment_cost
        }

class EncryptedMedicalRecord:
    """加密的医疗记录"""

    def __init__(self, original_record: MedicalRecord = None):
        self.patient_id_hash = hash(original_record.patient_id) if original_record else None
        self.encrypted_age = None
        self.encrypted_bmi = None
        self.encrypted_blood_pressure_systolic = None
        self.encrypted_blood_pressure_diastolic = None
        self.encrypted_blood_sugar = None
        self.encrypted_cholesterol = None
        self.encrypted_has_diabetes = None
        self.encrypted_treatment_cost = None

    def encrypt_fields(self, record: MedicalRecord, crypto, public_key: dict):
        """加密医疗记录的所有字段"""
        try:
            # 对浮点字段进行缩放（保留2位小数精度）
            self.encrypted_age = crypto.encrypt(record.age, public_key)
            print(self.encrypted_age)
            self.encrypted_bmi = crypto.encrypt(int(record.bmi * 100), public_key)
            self.encrypted_blood_pressure_systolic = crypto.encrypt(record.blood_pressure_systolic, public_key)
            self.encrypted_blood_pressure_diastolic = crypto.encrypt(record.blood_pressure_diastolic, public_key)
            self.encrypted_blood_sugar = crypto.encrypt(int(record.blood_sugar * 100), public_key)
            self.encrypted_cholesterol = crypto.encrypt(record.cholesterol, public_key)
            self.encrypted_has_diabetes = crypto.encrypt(record.has_diabetes, public_key)
            print(self.encrypted_treatment_cost)
            self.encrypted_treatment_cost = crypto.encrypt(record.treatment_cost, public_key)
        except Exception as e:
            print(f"加密错误: {e}")
            raise

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典（只包含加密数据）"""
        return {
            'patient_id_hash': self.patient_id_hash,
            'encrypted_age': self.encrypted_age,
            'encrypted_bmi': self.encrypted_bmi,
            'encrypted_blood_pressure_systolic': self.encrypted_blood_pressure_systolic,
            'encrypted_blood_pressure_diastolic': self.encrypted_blood_pressure_diastolic,
            'encrypted_blood_sugar': self.encrypted_blood_sugar,
            'encrypted_cholesterol': self.encrypted_cholesterol,
            'encrypted_has_diabetes': self.encrypted_has_diabetes,
            'encrypted_treatment_cost': self.encrypted_treatment_cost
        }