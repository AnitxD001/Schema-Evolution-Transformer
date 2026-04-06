import pandas as pd
import random
from faker import Faker

fake = Faker('en_IN') # Using Indian names/context
data = []

departments = ['Power', 'Computer Science', 'Electronics', 'Mechanical', 'IT', 'Electrical', 'Chemical', 'Metallurgy']

for i in range(1, 101):
    name = fake.name()
    email = f"{name.lower().replace(' ', '.')}@ju.edu"
    phone = fake.msisdn()[:10]
    
    # Create the "Messy" strings
    student_info = f"{name} | {email} | {phone}"
    
    dept = random.choice(departments)
    roll = f"2026-{random.randint(1000, 9999)}"
    academic_info = f"{dept} - Roll: {roll} - Sem: {random.randint(1, 8)}"
    
    data.append([i, student_info, academic_info])

df = pd.DataFrame(data, columns=['id', 'student_blob', 'academic_blob'])
df.to_csv("college_students_messy.csv", index=False)
print("✅ Created college_students_messy.csv with 100 records.")