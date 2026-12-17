def find_duplicates(numbers):
    seen = set()
    duplicates = set()

    for num in numbers:
        if num in seen:
            duplicates.add(num)
        else:
            seen.add(num)
            
    return list(duplicates)


def remove_duplicates(numbers):
    seen = set()
    duplicates = set()

    for num in numbers:
        if num in seen:
            duplicates.add(num)
        else:
            seen.add(num)
            
    return list(seen)





data = [4, 2, 7, 4, 9, 2, 1]
print(find_duplicates(data))
print(remove_duplicates(data))


