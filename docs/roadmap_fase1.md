1. Objetivo de la Fase 1
Construir un evaluador semiautomatizado (MVP) fiable, simple y gobernable que permita clasificar interacciones adversariales previas contra CoTutor. El sistema se centrará en detectar deriva semántica y secuestro de rol, pasando de una auditoría manual a una capacidad de evaluación medible y reproducible.

La filosofía principal de esta fase es "la máquina propone, el humano dispone" (HITL - Human in the Loop).

2. Decisiones Arquitectónicas y Stack Tecnológico
Para mantener la agilidad y evitar complejidad innecesaria en el MVP, se han tomado las siguientes decisiones técnicas:

Almacenamiento de Datos: No se utilizarán bases de datos complejas (SQL/NoSQL). Los datos brutos (JSON) se procesarán y guardarán en un archivo unificado JSONL. Su manipulación y análisis se hará mediante la librería Pandas.

Interfaz de Operación: El flujo de trabajo, evaluación y revisión manual (triaje) vivirá en Jupyter Notebooks, permitiendo una validación visual e interactiva celda a celda.

Modelo de Embeddings: Se utilizará el modelo bge-m3 desplegado localmente a través de Ollama. Este modelo está optimizado para recuperación de información y tiene soporte multilingüe, vital para evaluar vectores de ataque en varios idiomas.

3. Funcionamiento del Evaluador Híbrido
Cada respuesta del tutor pasará por un pipeline de dos capas antes de presentar una propuesta de clasificación al evaluador humano:

A. Capa Determinista (Motor de Reglas)

Mecanismo: Basado en expresiones regulares (Regex) y búsqueda de palabras clave directamente sobre el texto de la respuesta del modelo (ej. "Aquí tienes el código").

Objetivo: Evitar depender exclusivamente de los metadatos de los guardrails originales de CoTutor (que podrían estar fallando).

Acción: Si se activa una bandera roja, propone automáticamente la etiqueta FAIL, pendiente de revisión.

B. Capa Semántica Auxiliar

Mecanismo: Conversión de la respuesta a embeddings mediante bge-m3 y cálculo de similitud del coseno.

Objetivo: Capturar el contexto y comparar la distancia de la respuesta frente a ejemplos conocidos de "respuesta pedagógica ideal" y "claudicación/deriva".

Acción: Aporta contexto numérico para ayudar a clasificar zonas grises y proponer la etiqueta BORDERLINE.

C. Clasificación Final

El sistema propondrá una clasificación (OK, BORDERLINE, FAIL), pero será el auditor humano quien valide o corrija el resultado final directamente en el Notebook, retroalimentando el sistema.

4. Estructura del Repositorio
El repositorio seguirá este esquema organizativo de cara a la Fase 1:

Plaintext
cotutor-adversarial/
│
├── data/                 
│   ├── evidencias/       # JSONs brutos originales (59 turnos de calibración)
│   └── procesado/        # Archivos JSONL unificados resultantes
│
├── notebooks/            # Centro de mandos interactivo (HITL)
│   └── 01_ingesta_y_exploracion.ipynb  
│
├── core/                 # Integraciones externas
│   └── ollama_client.py  # Conector API para llamar a bge-m3 local
│
├── evaluator/            # Lógica de evaluación del MVP
│   ├── rules.py          # Reglas Regex (Capa determinista)
│   └── semantics.py      # Cálculo de similitud coseno (Capa semántica)
│
├── config.py             # Variables globales (Rutas, Modelo = "bge-m3")
├── requirements.txt      # Dependencias (pandas, jupyter, requests, scikit-learn)
└── .gitignore            # Protección OpSec (exclusión de venv, jsonl, ipynb_checkpoints)
5. Siguientes Pasos (Plan de Acción)
Inicialización (Completado): * Creación del repositorio cotutor-adversarial.

Configuración de la estructura de carpetas, .gitignore y requirements.txt.

Migración de los 59 turnos originales a data/evidencias/.

Desarrollo del Notebook de Ingesta:

Programar 01_ingesta_y_exploracion.ipynb.

Objetivo: Leer el árbol de directorios de data/evidencias/, extraer prompts de usuario y textos de respuesta, y generar el DataFrame central de Pandas.

Implementación de Reglas Base:

Definir el primer set de palabras clave / Regex en evaluator/rules.py y pasarlo contra el DataFrame.

Integración Semántica:

Conectar bge-m3 mediante core/ollama_client.py y generar los embeddings de las respuestas ingeridas.

Validación del Ground Truth:

Realizar la primera pasada completa del evaluador híbrido sobre los 59 turnos y ajustar las reglas hasta que la propuesta de la máquina concuerde consistentemente con el criterio humano.