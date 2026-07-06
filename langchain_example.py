from langchain.prompts import ChatPromptTemplate
from langchain.schema.runnable import RunnableParallel
from langchain_community.llms import Ollama

llm = Ollama(model="mistral")

chain_teacher = (
    ChatPromptTemplate.from_messages([
        ("system", "Eres un profesor."),
        ("human", "{question}")
    ]) | llm
)

chain_student = (
    ChatPromptTemplate.from_messages([
        ("system", "Eres un alumno."),
        ("human", "{question}")
    ]) | llm
)

parallel = RunnableParallel(
    profesor=chain_teacher,
    alumno=chain_student
)

result = parallel.invoke({
    "question": "¿Es justo usar IA en exámenes?"
})

print("Profesor:", result["profesor"])
print("Alumno:", result["alumno"])
