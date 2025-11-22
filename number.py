import random
from pathlib import Path

usernames = set()

while len(usernames) < 3000:
    # توليد 4 خانات أرقام
    digits = [str(random.randint(0, 9)) for _ in range(4)]
    
    # كم رمز نضيف (0 أو 1 أو 2)
    num_symbols = random.choice([1, 2])
    
    # اختر مواقع عشوائية وحط فيها نقطة أو شرطة
    for idx in random.sample(range(4), num_symbols):
        digits[idx] = random.choice(['.', '_'])
    
    username = "".join(digits)
    
    # منع تكرار نقطتين أو شرطتين متتاليتين
    if '..' in username or '__' in username:
        continue
    
    usernames.add(username)

# حفظ على سطح المكتب
desktop_path = Path("C:/Users/Administrator/Desktop/My Monitor/data/usernames.txt")

with desktop_path.open("w") as f:
    for u in usernames:
        f.write(u + "\n")

print("تم توليد وحفظ 3000 يوزر في سطح المكتب:", desktop_path)

# عرض عينة
for u in list(usernames)[:50]:
    print(u)
