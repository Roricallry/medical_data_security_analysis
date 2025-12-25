"""
@FileName：medical_stats.py
@Description：
@Author：Hekunming
@Time：2025/11/21 14:26
@python-version: 
"""
import numpy as np
from typing import List, Dict, Any

from medical_core.medical_models import EncryptedMedicalRecord
from medical_core.paillier_engine import PaillierEncryption


class MedicalStatistics:
    """
    医疗数据同态统计分析引擎
    支持在加密数据上执行各种统计计算
    """

    def __init__(self, crypto_system: PaillierEncryption):
        self.crypto = crypto_system

    def calculate_age_statistics(self, encrypted_records: List[EncryptedMedicalRecord]) -> Dict[str, Any]:
        """
        计算年龄统计信息
        """
        print("计算年龄统计...")

        # 提取加密的年龄数据
        encrypted_ages = [record.encrypted_age for record in encrypted_records]

        # 同态求和
        encrypted_sum = self._homomorphic_sum(encrypted_ages)
        total_age = self.crypto.decrypt(encrypted_sum)

        # 计算平均值
        avg_age = total_age / len(encrypted_ages)

        # 计算年龄分布（简化版本）
        age_distribution = self._estimate_age_distribution(encrypted_ages)

        return {
            'average_age': round(avg_age, 2),
            'total_patients': len(encrypted_ages),
            'age_distribution': age_distribution,
            'total_age_sum': total_age
        }

    # 同时修复其他可能的问题
    def calculate_bmi_statistics(self, encrypted_records: List[EncryptedMedicalRecord]) -> Dict[str, Any]:
            """
            计算BMI统计信息
            """
            print("计算BMI统计...")

            encrypted_bmis = [record.encrypted_bmi for record in encrypted_records]

            if not encrypted_bmis:
                return {
                    'average_bmi': 0,
                    'bmi_categories': {},
                    'total_patients': 0
                }

            encrypted_sum = self._homomorphic_sum(encrypted_bmis)

            # 解密并还原缩放（之前乘以了100）
            total_bmi_scaled = self.crypto.decrypt(encrypted_sum)
            avg_bmi = total_bmi_scaled / len(encrypted_bmis) / 100.0

            # 分类统计
            bmi_categories = self._analyze_bmi_categories(encrypted_bmis)

            return {
                'average_bmi': float(avg_bmi),  # 明确转换为float
                'bmi_categories': bmi_categories,
                'total_patients': len(encrypted_bmis)
            }

    def calculate_disease_prevalence(self, encrypted_records: List[EncryptedMedicalRecord],
                                     disease_indicator: str = 'has_diabetes') -> Dict[str, Any]:
        """
        计算疾病患病率
        disease_indicator: 疾病指示字段，如 'has_diabetes'
        """
        print(f"计算{disease_indicator}患病率...")

        # 获取加密的疾病指示器字段
        encrypted_indicators = []
        for record in encrypted_records:
            if hasattr(record, f'encrypted_{disease_indicator}'):
                encrypted_indicators.append(getattr(record, f'encrypted_{disease_indicator}'))

        if not encrypted_indicators:
            raise ValueError(f"未找到疾病指示器字段: {disease_indicator}")

        # 同态求和得到病例总数
        encrypted_case_sum = self._homomorphic_sum(encrypted_indicators)
        total_cases = self.crypto.decrypt(encrypted_case_sum)

        prevalence = total_cases / len(encrypted_indicators)

        return {
            'disease_indicator': disease_indicator,
            'prevalence_rate': round(prevalence * 100, 2),  # 转换为百分比
            'case_count': total_cases,
            'total_population': len(encrypted_indicators),
            'percentage': f"{prevalence * 100:.2f}%"
        }

    def calculate_blood_pressure_statistics(self, encrypted_records: List[EncryptedMedicalRecord]) -> Dict[str, Any]:
        """
        计算血压统计
        """
        print("计算血压统计...")

        encrypted_systolic = [record.encrypted_blood_pressure_systolic for record in encrypted_records]
        encrypted_diastolic = [record.encrypted_blood_pressure_diastolic for record in encrypted_records]

        # 计算平均值
        avg_systolic = self.crypto.decrypt(self._homomorphic_sum(encrypted_systolic)) / len(encrypted_systolic)
        avg_diastolic = self.crypto.decrypt(self._homomorphic_sum(encrypted_diastolic)) / len(encrypted_diastolic)

        # 血压分类
        bp_classification = self._classify_blood_pressure(encrypted_systolic, encrypted_diastolic)

        return {
            'average_systolic': round(avg_systolic, 1),
            'average_diastolic': round(avg_diastolic, 1),
            'blood_pressure_classification': bp_classification,
            'total_patients': len(encrypted_systolic)
        }

    # 在 medical_stats.py 中修复 calculate_treatment_cost_analysis 方法
    def calculate_treatment_cost_analysis(self, encrypted_records: List[EncryptedMedicalRecord]) -> Dict[str, Any]:
        """
        治疗费用分析
        """
        print("计算治疗费用分析...")

        encrypted_costs = [record.encrypted_treatment_cost for record in encrypted_records]

        if not encrypted_costs:
            return {
                'total_treatment_cost': 0,
                'average_treatment_cost': 0,
                'cost_distribution': {},
                'total_patients': 0
            }

        # 总费用和平均费用
        total_cost = self.crypto.decrypt(self._homomorphic_sum(encrypted_costs))
        avg_cost = total_cost / len(encrypted_costs)

        # 费用分布（简化估算）
        cost_distribution = self._estimate_cost_distribution(encrypted_costs)

        return {
            'total_treatment_cost': int(total_cost),  # 确保是整数
            'average_treatment_cost': float(avg_cost),  # 明确转换为float
            'cost_distribution': cost_distribution,
            'total_patients': len(encrypted_costs)
        }



    def risk_factor_analysis(self, encrypted_records: List[EncryptedMedicalRecord],
                             outcome_field: str = 'has_diabetes') -> Dict[str, Any]:
        """
        风险因素分析（简化版本）
        分析年龄、BMI等与疾病的关联
        """
        print(f"进行{outcome_field}风险因素分析...")

        # 提取病例组和对照组的加密数据
        case_group = []
        control_group = []

        for record in encrypted_records:
            if hasattr(record, f'encrypted_{outcome_field}'):
                # 这里简化处理，实际应该使用更复杂的同态计算
                if self.crypto.decrypt(getattr(record, f'encrypted_{outcome_field}')) == 1:
                    case_group.append(record)
                else:
                    control_group.append(record)

        # 计算病例组和对照组的平均年龄、BMI差异
        risk_factors = {}

        if case_group and control_group:
            # 年龄差异
            avg_age_cases = self.calculate_age_statistics(case_group)['average_age']
            avg_age_controls = self.calculate_age_statistics(control_group)['average_age']
            risk_factors['age_difference'] = round(avg_age_cases - avg_age_controls, 2)

            # BMI差异
            avg_bmi_cases = self.calculate_bmi_statistics(case_group)['average_bmi']
            avg_bmi_controls = self.calculate_bmi_statistics(control_group)['average_bmi']
            risk_factors['bmi_difference'] = round(avg_bmi_cases - avg_bmi_controls, 2)

        return {
            'outcome': outcome_field,
            'case_group_size': len(case_group),
            'control_group_size': len(control_group),
            'risk_factors': risk_factors,
            'interpretation': self._interpret_risk_factors(risk_factors)
        }

    def comprehensive_health_report(self, encrypted_records: List[EncryptedMedicalRecord]) -> Dict[str, Any]:
        """
        生成综合健康报告
        """
        print("生成综合健康报告...")

        report = {
            'summary': {
                'total_patients': len(encrypted_records),
                'report_timestamp': np.datetime64('now').astype(str)
            },
            'demographics': self.calculate_age_statistics(encrypted_records),
            'physical_metrics': {
                'bmi': self.calculate_bmi_statistics(encrypted_records),
                'blood_pressure': self.calculate_blood_pressure_statistics(encrypted_records)
            },
            'disease_metrics': {
                'diabetes_prevalence': self.calculate_disease_prevalence(encrypted_records, 'has_diabetes')
            },
            'economic_metrics': {
                'treatment_costs': self.calculate_treatment_cost_analysis(encrypted_records)
            },
            'risk_analysis': self.risk_factor_analysis(encrypted_records, 'has_diabetes')
        }

        return report

    # ========== 辅助方法 ==========

    def _homomorphic_sum(self, encrypted_values: List[int]) -> int:
        """同态求和多个加密值"""
        if not encrypted_values:
            return 0

        result = encrypted_values[0]
        for value in encrypted_values[1:]:
            result = self.crypto.homomorphic_add(result, value)

        return result

    def _estimate_age_distribution(self, encrypted_ages: List[int]) -> Dict[str, int]:
        """
        估算年龄分布
        """
        # 解密少量样本来估算分布（出于性能考虑）
        sample_size = min(10, len(encrypted_ages))
        sampled_indices = np.random.choice(len(encrypted_ages), sample_size, replace=False)

        age_groups = {'18-30': 0, '31-45': 0, '46-60': 0, '61+': 0}

        for idx in sampled_indices:
            age = self.crypto.decrypt(encrypted_ages[idx])
            if age <= 30:
                age_groups['18-30'] += 1
            elif age <= 45:
                age_groups['31-45'] += 1
            elif age <= 60:
                age_groups['46-60'] += 1
            else:
                age_groups['61+'] += 1

        # 按比例缩放回总样本量
        scale_factor = len(encrypted_ages) / sample_size
        for key in age_groups:
            age_groups[key] = int(age_groups[key] * scale_factor)

        return age_groups

    def _analyze_bmi_categories(self, encrypted_bmis: List[int]) -> Dict[str, int]:
        """分析BMI分类"""
        categories = {
            'Underweight (<18.5)': 0,
            'Normal (18.5-24.9)': 0,
            'Overweight (25-29.9)': 0,
            'Obese (≥30)': 0
        }

        # 采样估算
        sample_size = min(15, len(encrypted_bmis))
        sampled_indices = np.random.choice(len(encrypted_bmis), sample_size, replace=False)

        for idx in sampled_indices:
            bmi_scaled = self.crypto.decrypt(encrypted_bmis[idx])
            bmi = bmi_scaled / 100.0  # 还原缩放

            if bmi < 18.5:
                categories['Underweight (<18.5)'] += 1
            elif bmi < 25:
                categories['Normal (18.5-24.9)'] += 1
            elif bmi < 30:
                categories['Overweight (25-29.9)'] += 1
            else:
                categories['Obese (≥30)'] += 1

        # 缩放回总样本
        scale_factor = len(encrypted_bmis) / sample_size
        for key in categories:
            categories[key] = int(categories[key] * scale_factor)

        return categories

    def _classify_blood_pressure(self, encrypted_systolic: List[int], encrypted_diastolic: List[int]) -> Dict[str, int]:
        """血压分类"""
        classifications = {
            'Normal': 0,
            'Elevated': 0,
            'Hypertension Stage 1': 0,
            'Hypertension Stage 2': 0
        }

        sample_size = min(12, len(encrypted_systolic))
        sampled_indices = np.random.choice(len(encrypted_systolic), sample_size, replace=False)

        for idx in sampled_indices:
            systolic = self.crypto.decrypt(encrypted_systolic[idx])
            diastolic = self.crypto.decrypt(encrypted_diastolic[idx])

            if systolic < 120 and diastolic < 80:
                classifications['Normal'] += 1
            elif systolic < 130 and diastolic < 80:
                classifications['Elevated'] += 1
            elif systolic < 140 or diastolic < 90:
                classifications['Hypertension Stage 1'] += 1
            else:
                classifications['Hypertension Stage 2'] += 1

        scale_factor = len(encrypted_systolic) / sample_size
        for key in classifications:
            classifications[key] = int(classifications[key] * scale_factor)

        return classifications

    def _estimate_cost_distribution(self, encrypted_costs: List[int]) -> Dict[str, int]:
        """估算费用分布"""
        distribution = {
            'Low (<5000)': 0,
            'Medium (5000-20000)': 0,
            'High (20000-40000)': 0,
            'Very High (>40000)': 0
        }

        sample_size = min(10, len(encrypted_costs))
        sampled_indices = np.random.choice(len(encrypted_costs), sample_size, replace=False)

        for idx in sampled_indices:
            cost = self.crypto.decrypt(encrypted_costs[idx])

            if cost < 5000:
                distribution['Low (<5000)'] += 1
            elif cost < 20000:
                distribution['Medium (5000-20000)'] += 1
            elif cost < 40000:
                distribution['High (20000-40000)'] += 1
            else:
                distribution['Very High (>40000)'] += 1

        scale_factor = len(encrypted_costs) / sample_size
        for key in distribution:
            distribution[key] = int(distribution[key] * scale_factor)

        return distribution

    def _interpret_risk_factors(self, risk_factors: Dict[str, float]) -> str:
        """解释风险因素分析结果"""
        interpretations = []

        if 'age_difference' in risk_factors:
            age_diff = risk_factors['age_difference']
            if age_diff > 5:
                interpretations.append("病例组明显比对照组年长")
            elif age_diff > 2:
                interpretations.append("病例组比对照组稍年长")
            elif age_diff < -2:
                interpretations.append("病例组比对照组年轻")
            else:
                interpretations.append("年龄差异不明显")

        if 'bmi_difference' in risk_factors:
            bmi_diff = risk_factors['bmi_difference']
            if bmi_diff > 2:
                interpretations.append("病例组BMI明显更高")
            elif bmi_diff > 0.5:
                interpretations.append("病例组BMI稍高")
            elif bmi_diff < -0.5:
                interpretations.append("病例组BMI较低")
            else:
                interpretations.append("BMI差异不明显")

        return "; ".join(interpretations) if interpretations else "无明显风险因素差异"