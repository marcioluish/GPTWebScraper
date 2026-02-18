"""
Company brochure generator: selects relevant links via LLM and generates a brochure.
"""
import json
from openai import OpenAI
from scraper import fetch_website_links, fetch_website_contents

MODEL_LINKS = "gpt-5-nano"
MODEL_BROCHURE = "gpt-4.1-mini"

link_system_prompt = """
You are provided with a list of links found on a webpage.
You are able to decide which of the links would be most relevant to include in a brochure about the company,
such as links to an About page, or a Company page, or Careers/Jobs pages.
You should respond in JSON as in this example:

{
    "links": [
        {"type": "about page", "url": "https://full.url/goes/here/about"},
        {"type": "careers page", "url": "https://another.full.url/careers"}
    ]
}
"""

brochure_system_prompt = """
You are an assistant that analyzes the contents of several relevant pages from a company website
and creates a short brochure about the company for prospective customers, investors and recruits.
Respond in markdown without code blocks.
Include details of company culture, customers and careers/jobs if you have the information.
"""


def _get_links_user_prompt(url):
    user_prompt = f"""
Here is the list of links on the website {url} -
Please decide which of these are relevant web links for a brochure about the company,
respond with the full https URL in JSON format.
Do not include Terms of Service, Privacy, email links.

Links (some might be relative links):

"""
    links = fetch_website_links(url)
    user_prompt += "\n".join(links)
    return user_prompt


def _select_relevant_links(url, client: OpenAI):
    response = client.chat.completions.create(
        model=MODEL_LINKS,
        messages=[
            {"role": "system", "content": link_system_prompt},
            {"role": "user", "content": _get_links_user_prompt(url)},
        ],
        response_format={"type": "json_object"},
    )
    result = response.choices[0].message.content
    return json.loads(result)


def _fetch_page_and_all_relevant_links(url, client: OpenAI):
    contents = fetch_website_contents(url)
    relevant_links = _select_relevant_links(url, client)
    result = f"## Landing Page:\n\n{contents}\n## Relevant Links:\n"
    for link in relevant_links["links"]:
        result += f"\n\n### Link: {link['type']}\n"
        result += fetch_website_contents(link["url"])
    return result


def _get_brochure_user_prompt(company_name, url, client: OpenAI):
    user_prompt = f"""
You are looking at a company called: {company_name}
Here are the contents of its landing page and other relevant pages;
use this information to build a short brochure of the company in markdown without code blocks.

"""
    user_prompt += _fetch_page_and_all_relevant_links(url, client)
    user_prompt = user_prompt[:5_000]
    return user_prompt


def stream_brochure(company_name, url, client: OpenAI):
    """
    Stream brochure chunks from the LLM. Yields accumulated markdown for Gradio streaming.
    """
    user_prompt = _get_brochure_user_prompt(company_name, url, client)
    stream = client.chat.completions.create(
        model=MODEL_BROCHURE,
        messages=[
            {"role": "system", "content": brochure_system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        stream=True,
    )
    response = ""
    for chunk in stream:
        delta = chunk.choices[0].delta.content or ""
        response += delta
        yield response
