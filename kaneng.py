import csv

with open("indic_languages.csv", "r", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)

    search = input("Enter string to search: ")

    found = False

    for row in reader:
        if search in row["English"] or search in row["Kannada"] or search in row["Hindi"]:

            print("\nString Found!")
            print("English:", row["English"])
            print("Kannada:", row["Kannada"])
            print("Hindi:", row["Hindi"])

            found = True

    if not found:
        print("String not found")