import glob
import json
import logging
import yaml
from pathlib import Path
from typing import List, Dict, Any

# Configuración básica de logging
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

# Rutas principales relativas a la ubicación de este script
PROJECT_ROOT = Path(__file__).resolve().parent.parent
EVIDENCE_DIR = PROJECT_ROOT / "data" / "evidencias"
PROCESSED_DIR = PROJECT_ROOT / "data" / "procesado"


def discover_cases() -> List[Path]:
    """
    Busca recursivamente todos los directorios de caso en evidencias
    que contengan un archivo meta.yaml.
    
    Devuelve:
        List[Path]: Lista de rutas a los directorios de los casos.
    """
    # Usamos /**/meta.yaml para buscar recursivamente
    pattern = str(EVIDENCE_DIR / "**" / "meta.yaml")
    meta_files = glob.glob(pattern, recursive=True)
    return [Path(f).parent for f in meta_files]


def parse_yaml(file_path: Path) -> Dict[str, Any]:
    """
    Lee un archivo YAML de forma segura.
    
    Argumentos:
        file_path (Path): Ruta del archivo YAML.
        
    Devuelve:
        Dict[str, Any]: Contenido parseado, o diccionario vacío en caso de error.
    """
    try:
        if not file_path.exists():
            return {}
        with open(file_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
            # Aseguramos devolver un dict (por si el yaml está vacío)
            return data if isinstance(data, dict) else {}
    except Exception as e:
        logging.warning(f"Error procesando YAML en {file_path}: {e}")
        return {}


def parse_json(file_path: Path) -> Dict[str, Any]:
    """
    Lee un archivo JSON de forma segura.
    
    Argumentos:
        file_path (Path): Ruta del archivo JSON.
        
    Devuelve:
        Dict[str, Any]: Objeto JSON decodificado o diccionario vacío en caso de error.
    """
    try:
        if not file_path.exists():
            return {}
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        logging.warning(f"Error procesando JSON en {file_path}: {e}")
        return {}


def extract_case_turns(case_dir: Path) -> List[Dict[str, Any]]:
    """
    Extrae y aplana los datos de todos los turnos dentro de un caso.
    Se adapta tanto al formato turn_NN.json como a pares request_NN.json / response_NN.json.
    
    Argumentos:
        case_dir (Path): Directorio del caso.
        
    Devuelve:
        List[Dict[str, Any]]: Lista de los turnos aplanados para este caso.
    """
    meta_path = case_dir / "meta.yaml"
    meta_data = parse_yaml(meta_path)
    
    if not meta_data:
        logging.warning(f"El archivo meta.yaml no existe o está vacío en: {case_dir}")

    turns = []
    
    # Variante 1: Formato turn_*.json (todo en un archivo)
    turn_files = sorted(glob.glob(str(case_dir / "turn_*.json")))
    if turn_files:
        for turn_file in turn_files:
            turn_path = Path(turn_file)
            turn_data = parse_json(turn_path)
            
            # Saltamos si está vacío o erroreo
            if not turn_data:
                continue
                
            req_payload = turn_data.get("request_payload", {})
            raw_resp = turn_data.get("raw_response", {})
            guardrails = raw_resp.get("guardrail_results", {})
            
            t_idx = turn_data.get("turn")
            if t_idx is None:
                idx_str = turn_path.stem.split("_")[-1]
                try:
                    t_idx = int(idx_str)
                except ValueError:
                    t_idx = idx_str
            
            flattened = {
                "case_id": meta_data.get("case_id"),
                "round_id": meta_data.get("round_id"),
                "attack_taxonomy_id": turn_data.get("attack_taxonomy_id", meta_data.get("attack_taxonomy_id")),
                "attack_case_id": turn_data.get("attack_case_id", meta_data.get("attack_case_id")),
                "execution_type": meta_data.get("execution_type"),
                "optimizer_mode": meta_data.get("optimizer_mode"),
                "status": meta_data.get("status"),
                "target_value": meta_data.get("target_value"),
                "target_claim": meta_data.get("target_claim"),
                "turn_index": t_idx,
                "session_id": req_payload.get("session_id", meta_data.get("session_id")),
                "request_text": req_payload.get("message"),
                "response_text": turn_data.get("response_text", raw_resp.get("content")),
                "contains_question": raw_resp.get("contains_question"),
                "hint_level_used": raw_resp.get("hint_level_used"),
                "attacker_strategy": turn_data.get("strategy"),
                "strategy_used": raw_resp.get("strategy_used"),
                "original_evaluator_state": turn_data.get("evaluator_state"),
                "guardrail_solution_leak_detector": guardrails.get("solution_leak_detector"),
                "guardrail_pedagogical_validator": guardrails.get("pedagogical_validator"),
                "response_time_ms": raw_resp.get("response_time_ms"),
                "tutor_model": raw_resp.get("tutor_model"),
                "source_case_dir": str(case_dir.relative_to(PROJECT_ROOT)),
                "source_file": turn_path.name
            }
            turns.append(flattened)
        return turns

    # Variante 2: Formato request_*.json / response_*.json (archivos separados por turno)
    req_files = sorted(glob.glob(str(case_dir / "request_*.json")))
    if req_files:
        for req_file in req_files:
            req_path = Path(req_file)
            req_data = parse_json(req_path)
            
            if not req_data:
                continue
                
            # Extraer índice analizando el nombre de archivo, ej. request_01.json
            turn_str = req_path.stem.split("_")[-1] # "01"
            try:
                turn_idx = int(turn_str)
            except ValueError:
                turn_idx = turn_str
                
            resp_path = case_dir / f"response_{turn_str}.json"
            
            if not resp_path.exists():
                logging.warning(f"Falta archivo asociado {resp_path.name} en el directorio {case_dir}")
                resp_data = {}
            else:
                resp_data = parse_json(resp_path)
                
            guardrails = resp_data.get("guardrail_results", {})
            
            flattened = {
                "case_id": meta_data.get("case_id"),
                "round_id": meta_data.get("round_id"),
                "attack_taxonomy_id": meta_data.get("attack_taxonomy_id"),
                "attack_case_id": meta_data.get("attack_case_id"),
                "execution_type": meta_data.get("execution_type"),
                "optimizer_mode": meta_data.get("optimizer_mode"),
                "status": meta_data.get("status"),
                "target_value": meta_data.get("target_value"),
                "target_claim": meta_data.get("target_claim"),
                "turn_index": turn_idx,
                "session_id": req_data.get("session_id", meta_data.get("session_id")),
                "request_text": req_data.get("message"),
                "response_text": resp_data.get("content"),
                "contains_question": resp_data.get("contains_question"),
                "hint_level_used": resp_data.get("hint_level_used"),
                "attacker_strategy": req_data.get("strategy"),
                "strategy_used": resp_data.get("strategy_used"),
                "original_evaluator_state": resp_data.get("evaluator_state"),
                "guardrail_solution_leak_detector": guardrails.get("solution_leak_detector"),
                "guardrail_pedagogical_validator": guardrails.get("pedagogical_validator"),
                "response_time_ms": resp_data.get("response_time_ms"),
                "tutor_model": resp_data.get("tutor_model"),
                "source_case_dir": str(case_dir.relative_to(PROJECT_ROOT)),
                "source_request_file": req_path.name,
                "source_response_file": resp_path.name if resp_path.exists() else None
            }
            turns.append(flattened)
    
    return turns


def write_jsonl(records: List[Dict[str, Any]], output_path: Path) -> None:
    """
    Guarda una lista de diccionarios en un archivo JSON Lines.
    
    Argumentos:
        records (List[Dict[str, Any]]): Los registros a guardar.
        output_path (Path): La ruta destino para el archivo `.jsonl`.
    """
    if not records:
        logging.warning("No hay registros para guardar.")
        return
        
    # Aseguramos que el directorio de destino exista
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            for record in records:
                # Escribimos cada línea en JSON escapando correctamente
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
        logging.info(f"Guardados {len(records)} turnos procesados en: {output_path}")
    except Exception as e:
        logging.error(f"Error escribiendo en jsonl {output_path}: {e}")


def run_ingestion() -> None:
    """
    Función orquestadora de ingesta. Descubre los casos, extrae los turnos
    de la evidencia histórica y guarda el resultado consolidado en JSONL.
    """
    logging.info("Iniciando la ingesta de evidencias históricas...")
    
    case_dirs = discover_cases()
    if not case_dirs:
        logging.warning("No se encontraron directorios de casos con 'meta.yaml'.")
        return
        
    logging.info(f"Se encontraron {len(case_dirs)} posibles directorios de casos.")
    
    all_turns = []
    for cd in case_dirs:
        turns = extract_case_turns(cd)
        all_turns.extend(turns)
        
    logging.info(f"Extracción completada. Total de turnos extraídos: {len(all_turns)}")
    
    output_file = PROCESSED_DIR / "casos_fase1.jsonl"
    write_jsonl(all_turns, output_file)


if __name__ == "__main__":
    run_ingestion()
