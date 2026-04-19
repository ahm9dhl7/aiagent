from functions.get_files_info import get_files_info

def run_test(*args):
    label = "current" if args[0] == "." else args[0]
    print(f"Result for {label}:")
    res = get_files_info(*args)
    res = res.split("\n")
    for line in res:
        print("  " + line)
    print()

# run_test("calculator", ".")
# run_test("calculator", "pkg")
# run_test("calculator", "/bin")
# run_test("calculator", "../")
print(get_files_info({}))