import json
import os
import re

from google import genai
from google.genai import errors as genai_errors

MODEL_NAME = "gemini-3.8-flash"

# Limita o conteúdo de cada fonte no prompt da análise para que páginas grandes
# não excedam o limite de tokens (RNF13).
MAX_SOURCE_CONTENT_CHARS = 10000
REVIEW_CATEGORIES = ("gaps", "contradictions", "complements")

# Itens formulados como veredito de verdade/falsidade são descartados (RN11).
VERDICT_PATTERN = re.compile(
    r"\b(verdadeir[oa]s?|fals[oa]s?|true|false|fake|mentira|veredito|verdict)\b",
    re.IGNORECASE,
)

_client: genai.Client | None = None


class GeminiUnavailableError(Exception):
    pass


class GeminiEmptyResponseError(Exception):
    pass


def _get_client() -> genai.Client:
    global _client
    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise GeminiUnavailableError("GEMINI_API_KEY não está configurada")
        _client = genai.Client(api_key=api_key)
    return _client


def _generate_json(prompt: str, schema: dict):
    client = _get_client()
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "response_schema": schema,
            },
        )
    except (genai_errors.ServerError, genai_errors.APIError) as error:
        raise GeminiUnavailableError(str(error)) from error
    except Exception as error:
        raise GeminiUnavailableError(str(error)) from error

    text = (response.text or "").strip()
    if not text:
        raise GeminiEmptyResponseError("O Gemini retornou uma resposta vazia")

    try:
        return json.loads(text)
    except json.JSONDecodeError as error:
        raise GeminiEmptyResponseError(
            "O Gemini retornou um formato JSON inválido"
        ) from error


def _generate_json_list(prompt: str) -> list[str]:
    items = _generate_json(
        prompt,
        {"type": "ARRAY", "items": {"type": "STRING"}}
    )

    if not isinstance(items, list):
        raise GeminiEmptyResponseError("O Gemini retornou um formato JSON inválido")

    items = [
        item.strip()
        for item in items
        if isinstance(item, str) and item.strip()
    ]

    if not items:
        raise GeminiEmptyResponseError("O Gemini não retornou itens válidos")

    return items


def identify_claims(content: str) -> list[str]:
    prompt = (
        "Você é um assistente especializado em verificação de fatos. "
        "Leia o conteúdo abaixo e identifique as afirmações factuais "
        "que podem ser verificadas. Retorne SOMENTE um array JSON de "
        "strings, com uma afirmação por string, sem comentários adicionais.\n\n"
        f"Conteúdo:\n{content}"
    )
    return _generate_json_list(prompt)


def generate_questions(claim_text: str) -> list[str]:
    prompt = (
        "Você é um assistente especializado em verificação de fatos. "
        "Com base na afirmação abaixo, gere perguntas orientadoras "
        "que ajudem um pesquisador a investigá-la e analisá-la criticamente. "
        "Retorne SOMENTE um array JSON de strings, sem comentários adicionais.\n\n"
        f"Afirmação:\n{claim_text}"
    )
    return _generate_json_list(prompt)


def generate_search_queries(claim_text: str) -> list[str]:
    prompt = (
        "Você é um assistente especializado em verificação de fatos. "
        "Com base na afirmação abaixo, sugira termos de busca e consultas "
        "para mecanismos de pesquisa que ajudem a encontrar fontes capazes "
        "de confirmá-la ou refutá-la. Retorne SOMENTE um array JSON de "
        "strings, sem comentários adicionais.\n\n"
        f"Afirmação:\n{claim_text}"
    )
    return _generate_json_list(prompt)


def search_sources(claim_text: str, query: str | None = None) -> list[dict]:
    client = _get_client()

    prompt = (
        "Você é um assistente especializado em verificação de fatos. "
        "Pesquise na web fontes confiáveis que ajudem a verificar a afirmação "
        "abaixo. Busque fontes que tanto confirmem quanto contradigam a afirmação. "
        "Para cada fonte encontrada, apresente um breve resumo do que ela informa, "
        "destacando sua relevância para a verificação da afirmação.\n\n"
        f"Afirmação:\n{claim_text}"
    )

    if query:
        prompt += f"\n\nUtilize esta consulta de pesquisa:\n{query}"

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config={"tools": [{"google_search": {}}]},
        )
    except Exception as error:
        raise GeminiUnavailableError(str(error)) from error

    candidates = response.candidates or []
    metadata = candidates[0].grounding_metadata if candidates else None

    if metadata is None or not metadata.grounding_chunks:
        return []

    excerpts_by_chunk: dict[int, list[str]] = {}

    for support in metadata.grounding_supports or []:
        text = (support.segment.text or "").strip() if support.segment else ""

        if not text:
            continue

        for idx in support.grounding_chunk_indices or []:
            excerpts_by_chunk.setdefault(idx, []).append(text)

    results = []
    seen_urls = set()

    for idx, chunk in enumerate(metadata.grounding_chunks):
        web = chunk.web

        if web is None or not web.uri or web.uri in seen_urls:
            continue

        seen_urls.add(web.uri)

        results.append(
            {
                "title": web.title or web.domain or web.uri,
                "url": web.uri,
                "excerpt": " ".join(excerpts_by_chunk.get(idx, [])) or None,
            }
        )

    return results


def review_claim(
    claim_text: str,
    evidences: list[dict],
    sources: list[dict]
) -> dict[str, list[dict]]:

    sources_text = "\n".join(
        f"- source_id={src['id']} | título: {src['title']} | URL: {src['url']}"
        + (
            f" | conteúdo: {src['content'][:MAX_SOURCE_CONTENT_CHARS]}"
            if src["content"]
            else ""
        )
        for src in sources
    )

    evidences_text = "\n".join(
        f"- evidence_id={ev['id']} | source_id={ev['source_id']}"
        f" | descrição: {ev['description']} | trecho: {ev['excerpt'] or ''}"
        for ev in evidences
    )

    prompt = (
        "Você é um assistente especializado em pensamento crítico. "
        "Analise a afirmação abaixo em conjunto com as evidências e as fontes "
        "registradas pelo pesquisador. Identifique lacunas (informações que "
        "estão faltando para analisar a afirmação), contradições (entre as "
        "evidências, as fontes ou a própria afirmação) e complementações "
        "(aspectos adicionais que merecem ser investigados). "
        "Cada item DEVE citar o evidence_id e/ou o source_id em que se baseia, "
        "utilizando exclusivamente os identificadores listados abaixo. "
        "NÃO declare se a afirmação é verdadeira ou falsa e não apresente "
        "nenhum veredito; a conclusão cabe ao pesquisador. "
        "Escreva os itens no mesmo idioma da afirmação.\n\n"
        f"Afirmação:\n{claim_text}\n\n"
        f"Evidências:\n{evidences_text or '(nenhuma)'}\n\n"
        f"Fontes:\n{sources_text or '(nenhuma)'}"
    )

    item_schema = {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING"},
            "evidence_id": {"type": "STRING", "nullable": True},
            "source_id": {"type": "STRING", "nullable": True},
        },
        "required": ["text"],
    }

    data = _generate_json(
        prompt,
        {
            "type": "OBJECT",
            "properties": {
                category: {
                    "type": "ARRAY",
                    "items": item_schema
                }
                for category in REVIEW_CATEGORIES
            },
            "required": list(REVIEW_CATEGORIES),
        },
    )

    if not isinstance(data, dict):
        raise GeminiEmptyResponseError("O Gemini retornou um formato JSON inválido")

    evidence_ids = {ev["id"] for ev in evidences}
    source_ids = {src["id"] for src in sources}

    review = {}

    for category in REVIEW_CATEGORIES:
        review[category] = []

        for item in data.get(category) or []:
            if not isinstance(item, dict):
                continue

            text = str(item.get("text") or "").strip()
            evidence_id = item.get("evidence_id")
            source_id = item.get("source_id")

            evidence_id = evidence_id if evidence_id in evidence_ids else None
            source_id = source_id if source_id in source_ids else None

            # Itens sem uma citação válida (RN12) ou com veredito (RN11)
            # são descartados.
            if not text or (evidence_id is None and source_id is None):
                continue

            if VERDICT_PATTERN.search(text):
                continue

            review[category].append(
                {
                    "text": text,
                    "evidence_id": evidence_id,
                    "source_id": source_id
                }
            )

    return review
