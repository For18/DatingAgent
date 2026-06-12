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

people_data_tools = [get_all_candidate_data]
