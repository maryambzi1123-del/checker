import random
import string
from pathlib import Path

random.seed(42)

letters = list(string.ascii_letters)  # تحويل الأحرف إلى قائمة
symbols = ['.', '.']

usernames = set()

while len(usernames) < 5000:
    first = random.choice(letters)
    repeated_letter = random.choice(string.ascii_lowercase)
    other_letters = [c for c in string.ascii_lowercase if c != repeated_letter]
    
    # هنا صححنا الدمج بين القوائم
    random_letter = random.choice(other_letters + letters)
    
    middle_three = [repeated_letter, repeated_letter, random_letter]
    
    # إضافة نقطة أو شرطة واحدة عشوائياً في أحد هذه الثلاث خانات
    if random.random() < 10.0:
        idx = random.randrange(3)
        middle_three[idx] = random.choice(symbols)
    
    random.shuffle(middle_three)
    
    username = first + ''.join(middle_three)
    usernames.add(username)

usernames_list = list(usernames)

desktop_path = Path("C:/Users/Administrator/Desktop/My Monitor/data/usernames.txt")

with desktop_path.open("w") as f:
    for u in usernames_list:
        f.write(u + "\n")

print("تم حفظ الملف بنجاح على سطح المكتب:", desktop_path)

# عرض أول 50 يوزر كعينة
for u in usernames_list[:50]:
    print(u)
