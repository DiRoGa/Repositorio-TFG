## Recursos TFG:
### Transformers:

[https://poloclub.github.io/transformer-explainer/](https://poloclub.github.io/transformer-explainer/)

[https://www.aprendemachinelearning.com/como-funcionan-los-transformers-espanol-nlp-gpt-bert/](https://www.aprendemachinelearning.com/como-funcionan-los-transformers-espanol-nlp-gpt-bert/)

[https://huggingface.co/learn/llm-course/chapter1/4](https://huggingface.co/learn/llm-course/chapter1/4)  (cap1)

#### Qué es un Transformer
Transformer: arquitectura central detrás de la Inteligencia Artificial (IA) en redes neuronales, utilizado para procesar datos. Su punto fuerte es trabajar en tareas que involucren tipos de datos sequenciales cómo texto y "vision", usando un mecanismo de atención. Al final, nos podemos referir a un Transformer cómo un modelo de lenguaje.

El proceso que sigue es que, a través del lenguaje en el que se entrena, desarrolla un entendimiento estadístico del mismo (pero no es muy útil en tareas demsiado específicas). Es por ello que una vez se a pre-entrenado el modelo, se lleva a través de un _transfer learning_ / _fine tuning_ (un refinamiento de datos vaya). Esto se logra con anotaciones colocadas por humanos de manera supervisada.

Un modelo de datos grande necesitará una gran cantidad de información a procesar, lo que puede generar una gran huella de carbono por emisiones de CO2. 

El modelo _Transformer_ fue originalmente diseñado para traducción.

- **Pretraining**
Entrenar un modelo desde el principio: se seleccionan pesos al azar para cada decisión, y el entrenamiento comienza sin conocimiento previo.

- **Fine-tuning**
Entrenar a un modelo después de que haya sido pre-entrenado. Para hacerlo, necesitas un modelo que previamente haya pasado por el _pretraining_ (duh) y después realizar un entrenamiento adicional con un _dataset_ específico a tu entrenamiento.

##### Partes del modelo
El modelo estará compuesto de dos bloques:
1. **Codificador (_encoder_):** recibe valores de entrada y crea una representación del mismo. Esto significa que el modelo esta optimizado para obtener un entendimiento dentro de la información que recibe.

2. **Decodificador (_decoder_):** utiliza la representación del codificador junto con otros inputs y genera una "sequencia objetivo". Esto significa que el modelo esta optimizado para generar valores de salida (resultados).

![alt text](transformers_blocks.svg)

Se pueden definir 3 modelos dependiendo de como se usan estas partes del modelo:
- _Encoder-only models_: buenos en tareas que requieran solo una compresión de los valores de entrada (clasificación, identificación).
- _Decoder-only models_: buenos en tareas generativas (generación de texto).
- _Encoder-decoder models_ / _sequence-to-sequence models_ : buenos en tareas generativas pero que requieran valores de entrada (traducción, resumenes).

##### Attention Layers
Los _Transformer models_ tienen una pieza fundamental dentro de ellos y es que están construidos usando "capas de atención" (o en inglés _attention layers_). Estas capas le dicen al modelo que presten especial atención en ciertos casos e específico (cómo pueden ser ciertas palabras en una frase enviada al modelo al lidiar con su representación).

##### Arquitectura original
![Arquitectura](image.png)

Los transformers tienen tres partes principales:
1. Embeddings: transforman la entrada del modelo a números.
2. Transformer blocks: 


### Large Language Models (LLM):

[https://huggingface.co/learn/llm-course/chapter0/1 ](https://huggingface.co/learn/llm-course/chapter0/1)(primeros capitulos)

[https://docs.ollama.com/](https://docs.ollama.com/) (ejecutar Ollama)

[https://python.langchain.com/docs/tutorials/](https://python.langchain.com/docs/tutorials/) (en caso de que Ollama no sea suficiente)

