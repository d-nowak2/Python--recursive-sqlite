
def recursive_sum(value):
    # Base Case
    if value == 0: return 0
    if value == 1: return 1

    # Recursive Case
    return recursive_sum(value - 1) + value

if __name__ == '__main__':
    value = 996
    print(recursive_sum(value))