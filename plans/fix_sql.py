import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('init_db.sql', 'r', encoding='utf-8') as f:
    content = f.read()

replacements = [
    ("emoji           VARCHAR(10) DEFAULT '⭐' COMMENT '备用emoji'", 
     "emoji           VARCHAR(10) DEFAULT 'star' COMMENT '备用emoji'"),
    ("emoji           VARCHAR(10) DEFAULT '😢'", 
     "emoji           VARCHAR(10) DEFAULT 'sad'"),
    ("emoji           VARCHAR(10) DEFAULT '📋'", 
     "emoji           VARCHAR(10) DEFAULT 'list'"),
    ("emoji           VARCHAR(10) DEFAULT '🎁'", 
     "emoji           VARCHAR(10) DEFAULT 'gift'"),
    ("emoji       VARCHAR(10) DEFAULT '🎁'", 
     "emoji       VARCHAR(10) DEFAULT 'gift'"),
]

for old, new in replacements:
    count = content.count(old)
    if count > 0:
        print(f"Replacing {count} occurrence(s): {repr(old[:20])}... -> {repr(new[:20])}...")
        content = content.replace(old, new)
    else:
        print(f"NOT FOUND: {repr(old[:30])}")

with open('init_db.sql', 'w', encoding='utf-8') as f:
    f.write(content)
print("\nDone! Fixed emoji defaults.")
