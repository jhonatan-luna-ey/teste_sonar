class CorrectlyNamedClass:
    @staticmethod
    def no_parameter():
        print("No parameters here")

    def another_error(self):
        print("No 'self' parameter here")

def correct_name_function():
    print(INVALID_VARIABLE)

def string_format_issue():
    print("Hello %s" % age)

def nested_conditions(i):
    if i < 10 and i < 5:
        print("Nested conditionals")

INVALID_VARIABLE = "This is defined after being used"
bugObject = CorrectlyNamedClass()
bugObject.no_parameter()
bugObject.another_error()

correct_name_function()

string_format_issue()

nested_conditions(3)