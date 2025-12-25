# create_test_data.py
import json
from medical_core.medical_models import MedicalRecord

def create_test_data(num_records=30, filename='test_data.json'):
    """创建测试数据文件"""
    records = []
    
    for i in range(num_records):
        record = MedicalRecord(f"test_patient_{i}")
        record.generate_random()
        records.append(record.to_dict())
    
    data = {'records': records}
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"已生成 {num_records} 条测试数据到 {filename}")

if __name__ == '__main__':
    create_test_data(30, 'test_data.json')