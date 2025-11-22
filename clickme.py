import random

# ---------- دوال الصيغ ----------

# 1️⃣ رباعي: 4 خانات، أحرف + أرقام، بدون شرطه أو نقطة
def format_4_random():
    letters = "abcdefghijklmnopqrstuvwxyz"
    digits = "0123456789"
    return "".join(random.choice(letters + digits) for _ in range(4))

# 2️⃣ شبه ثلاثي بشرطة: 3 أحرف/أرقام + _ في أي خانة
def format_sh3_underscore():
    letters = "abcdefghijklmnopqrstuvwxyz"
    digits = "0123456789"
    chars = [random.choice(letters + digits) for _ in range(3)]
    pos = random.randint(0, 3)
    chars.insert(pos, "_")
    return "".join(chars)

# 3️⃣ شبه ثلاثي بشرطة محدد: 3 أحرف محددة + _
def format_sh3_underscore_custom():
    allowed = "unmioreswxzcv"
    chars = [random.choice(allowed) for _ in range(3)]
    pos = random.randint(0, 3)
    chars.insert(pos, "_")
    return "".join(chars)

# 4️⃣ شبه ثلاثي نقطة: 3 أحرف/أرقام + . في أي خانة
def format_sh3_dot():
    letters = "abcdefghijklmnopqrstuvwxyz"
    digits = "0123456789"
    chars = [random.choice(letters + digits) for _ in range(3)]
    pos = random.randint(0, 3)
    chars.insert(pos, ".")
    return "".join(chars)

# 5️⃣ شبه ثلاثي نقطة محدد: 3 أحرف محددة + .
def format_sh3_dot_custom():
    allowed = "unmioreswxzcv"
    chars = [random.choice(allowed) for _ in range(3)]
    pos = random.randint(0, 3)
    chars.insert(pos, ".")
    return "".join(chars)

# 6️⃣ ثلاثي: 3 أحرف فقط
def format_3_letters():
    letters = "abcdefghijklmnopqrstuvwxyz"
    return "".join(random.choice(letters) for _ in range(3))

# 7️⃣ شبه ثنائي: 2 أحرف/أرقام + _ في أي خانة
def format_sh2_underscore():
    letters = "abcdefghijklmnopqrstuvwxyz"
    digits = "0123456789"
    chars = [random.choice(letters + digits) for _ in range(2)]
    pos = random.randint(0, 2)
    chars.insert(pos, "_")
    return "".join(chars)

# ---------- قائمة الصيغ ----------

formats = {
    "1": ("رباعي", format_4_random),
    "2": ("شبه ثلاثي شرطه", format_sh3_underscore),
    "3": ("شبه ثلاثي شرطه محدد", format_sh3_underscore_custom),
    "4": ("شبه ثلاثي نقطه", format_sh3_dot),
    "5": ("شبه ثلاثي نقطه محدد", format_sh3_dot_custom),
    "6": ("ثلاثي", format_3_letters),
    "7": ("شبه ثنائي", format_sh2_underscore)
}

# ---------- التوليد ----------

def generate_usernames(choice):
    count = 8000
    name, func = formats[choice]
    usernames = [func() for _ in range(count)]
    
    # حفظ الملف
    with open("usernames.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(usernames))
    
    print(f"\n✅ تم توليد {count} يوزر بصيغة: {name}")
    print("📁 تم حفظها في ملف: usernames.txt")

# ---------- البرنامج الرئيسي ----------

if __name__ == "__main__":
    print("اختر الصيغة:\n")
    for num, (name, _) in formats.items():
        print(f"{num} - {name}")
    
    choice = input("\nادخل رقم الصيغة: ")
    
    if choice not in formats:
        print("❌ اختيار غير صحيح")
    else:
        generate_usernames(choice)
