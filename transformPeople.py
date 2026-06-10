import json
from llama_index.llms.lmstudio import LMStudio
from llama_index.core.agent.workflow import FunctionAgent

sourceFilePath = "data/people_raw.json"
resultFilePath = "data/people.json"

llm = LMStudio(
    model_name = "google/gemma-4-e4b",
    base_url="http://127.0.0.1:1234/v1",
    temperature = 0.7,
)

def generateBio(person) -> str:
    return str(llm.complete(f"""
        Given the following personal information:
        Name: {person["first_name"]} {person["last_name"]}
        Gender: {person["gender"]}
        Age: {person["age"]}
        Employment: {person["job_title"]} at {person["company"]}

        Please give an 'about me' for this person.
        Include traits that would be relevant in a dating/relationship context.
        Keep it short, around 4 sentences.
        Write as if *you* are this person, so use "i".
        If any of the above info is included and it is not a name, use the translated version *instead of* the original.
        **Only** include the bio.
    """))

def withBio(person, bio: str):
    result = person.copy()
    result["bio"] = bio
    return result

with open(sourceFilePath, "r") as sourceFile:
    sourceData = json.load(sourceFile)
    sourcePersons = sourceData["persons"]
    resultPersons = []
    for i in range(len(sourcePersons)):
        person = sourcePersons[i]
        print(f"Generating bio for user {i + 1}/{len(sourcePersons)}")
        resultBio = generateBio(person)
        resultPerson = withBio(person, resultBio)
        print(f"{resultPerson["first_name"]}'s bio: {resultBio}'")
        resultPersons.append(resultPerson)

    with open(resultFilePath, "w") as resultFile:
        print(f"Writing to {resultFilePath}")
        json.dump(resultPersons, resultFile, indent="\t")
