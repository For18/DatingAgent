import json
import re
from typing import Optional

people_data_file_path = "data/people.json"

people_description = """
Includes:
- Gender
- First/last name
- Birthdate, age
- Email, phone 
- Address
- Workplace, job title
"""

def get_all_candidate_data() -> str:
    f"""
    Retrieves all data about all known people candidates
    {people_description}
    """
    with open(people_data_file_path, "r") as file:
        return file.read()

def query_candidates(
    gender: Optional[str] = None,
    min_age: str | int = "18", max_age: str | int = "100",
    email_required: bool = False,
    phone_required: bool = False,
    city_regex: Optional[str] = None,
    state_regex: Optional[str] = None,
    country_regex: Optional[str] = None,
    job_title_regex: Optional[str] = None,
) -> str: 
    f"""
    Retrieves data about people candidates matching the specified criteria provided as arguments.
    For optimal results, call this multiple times with varied and specific filters

    "gender" expects "male" or "female"
    The age filters expect an **integer**: "26", "35" etc.
    Regexes are full matched: /hello/ + "hello world" -> false
    Regexes are case-insensitive: /hello/ + "Hello" -> true
    The `city`, `state`, and `country` need to be separated; split locations into these fields, so NOT "place.*country"

    Returns a JSON string of the filtered candidates
    """

    min_age, max_age = int(min_age), int(max_age)

    if gender is not None and (gender.lower() != "male" and gender.lower() != "female"):
        raise ValueError(f"Invalid gender {gender}")
    if (min_age < 18):
        raise ValueError("No pedophelia allowed")
    if (max_age > 100):
        max_age = 100

    with open(people_data_file_path, "r") as file:
        persons = json.load(file)

        if gender: persons = [p for p in persons if p["gender"] == gender.lower()]
        persons = [p for p in persons if p["age"] >= min_age and p["age"] <= max_age]
        if email_required: persons = [p for p in persons if p["email"] != None]
        if phone_required: persons = [p for p in persons if p["phone"] != None]
        
        if city_regex: persons = [p for p in persons if re.fullmatch(city_regex, p["city"], re.IGNORECASE)]
        if state_regex: persons = [p for p in persons if re.fullmatch(state_regex, p["state"], re.IGNORECASE)]
        if country_regex: persons = [p for p in persons if re.fullmatch(country_regex, p["country"], re.IGNORECASE)]

        if job_title_regex: persons = [p for p in persons if re.fullmatch(job_title_regex, p["job_title"], re.IGNORECASE)]

        return json.dumps(persons)

people_data_tools = [get_all_candidate_data, query_candidates]
