import re

text = "Date of Birth: 25-Nov-2002"

pattern = r'(\d{2})-(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)-(\d{4})'

result = re.search(pattern, text, re.IGNORECASE)

if result:
    print("Day:", result.group(1))
    print("Month:", result.group(2))
    print("Year:", result.group(3))
else:
    print("DOB not found")