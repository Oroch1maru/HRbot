import re
import unicodedata


EMOJI_PATTERN = re.compile(
    "["
    "\U0001F600-\U0001F64F" 
    "\U0001F300-\U0001F5FF"  
    "\U0001F680-\U0001F6FF"
    "\U0001F700-\U0001F77F"  
    "\U0001F780-\U0001F7FF"  
    "\U0001F800-\U0001F8FF"
    "\U0001F900-\U0001F9FF"  
    "\U0001FA00-\U0001FA6F"  
    "\U0001FA70-\U0001FAFF" 
    "\U00002702-\U000027B0" 
    "\U000024C2-\U0001F251"
    "]+",
    flags=re.UNICODE,
)


def normalize_user_query(text: str) -> str:
    if not text:
        return ""

    text = unicodedata.normalize("NFKC", text)

    text = EMOJI_PATTERN.sub("", text)

    text = "".join(ch for ch in text if unicodedata.category(ch)[0] != "C" or ch in "\n\t ")

    text = re.sub(r"([,.!?;:<>(){}\[\]\"'`~@#$%^&*+=|\\/_-])\1+", r"\1", text)

    text = re.sub(r"\s+", " ", text)

    max_length = 500
    if len(text) > max_length:
        text = text[:max_length].rsplit(" ", 1)[0]

    return text.strip()

if __name__ == "__main__":
    print(normalize_user_query("😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀<<<<<<<<<<<<<Hello,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,                         world😀😀!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!😀😀!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!"))