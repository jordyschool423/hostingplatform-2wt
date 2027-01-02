def first_char_is_small(identifier):
    if 'a'<= identifier[0] <='z':
        return True
    return False

def only_allowed_chars(identifier):
    for char in identifier:
        if not ( 'a' <= char <= 'z' or '0' <= char <= '9' or char == '-'):
            return False
    return True


def validate_identifier(identifier):
    if isinstance(identifier,str) and 3<=len(identifier)<=32:
        if first_char_is_small(identifier):
            if only_allowed_chars(identifier):
                return True
    return False