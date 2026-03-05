def reverse_string(s):
    # Base Case
    if len(s) <= 1: return s

    # Recursive Case
    last_char = s[-1]
    remaining_s = s[0:-1]

    return last_char + reverse_string(remaining_s)

if __name__ == '__main__':
    print(reverse_string('hello world'))