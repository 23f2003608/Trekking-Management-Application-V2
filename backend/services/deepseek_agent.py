from datetime import date
import json
import os
from pathlib import Path
import re
from typing import Any, Dict, List, Optional, Tuple
import requests

from config import BASE_DIR, ENV_FILE, parse_env_file
from services.agent_tools import (
    FlaskAPIClient,
    execute_tool,
    get_tools_for_roles,
)

MAX_TOOL_ROUNDS = 8
MAX_HISTORY_MESSAGES = 20
PLACEHOLDER_KEYS = {'', 'your_deepseek_api_key_here', 'sk-your-key-here', 'changeme'}

_FRONTMATTER_RE = re.compile(r'^\s*---\s*\n.*?\n---\s*\n?', re.DOTALL)

_FALLBACK_UNSLOP_RULES = (
    "Write in plain, direct human prose. Cut AI tells from every reply.\n"
    "- Never use em dashes or en dashes. Use periods or commas instead.\n"
    "- Skip chatbot filler and sycophancy (no 'Great question!', 'Certainly!', 'Of course!', 'I hope this helps!', 'Let me know if...').\n"
    "- Avoid AI buzzwords (crucial, delve, enhance, fostering, interplay, intricate, landscape, pivotal, showcase, tapestry, testament, underscore, vibrant, utilize, leverage, facilitate).\n"
    "- Use plain verbs ('is', 'has', 'use') instead of 'serves as', 'boasts', 'features'.\n"
    "- Use sentence case for headings, straight quotes, no decorative emojis, and avoid bolding every noun.\n"
    "- Say the concrete fact or number directly in active voice. Keep sentences short and readable."
)


def _find_unslop_skill_path() -> Optional[Path]:
    """Locates the UNSLOP skill.md file from env override, project .agents, or ~/.agents."""
    env_vals = parse_env_file(ENV_FILE)
    override = (env_vals.get('UNSLOP_SKILL_PATH') or os.environ.get('UNSLOP_SKILL_PATH') or '').strip()
    candidates: List[Path] = []
    if override:
        candidates.append(Path(override).expanduser())

    repo_root = BASE_DIR.parent
    for root in (repo_root, Path.home()):
        for folder in ('UNSLOP', 'unslop'):
            for filename in ('skill.md', 'SKILL.md'):
                candidates.append(root / '.agents' / 'skills' / folder / filename)

    for path in candidates:
        if path.is_file():
            return path
    return None


def load_unslop_guidelines() -> Tuple[str, Optional[str]]:
    """Loads the UNSLOP writing skill from disk (stripped of frontmatter), with a clean fallback."""
    skill_path = _find_unslop_skill_path()
    if skill_path is not None:
        try:
            raw = skill_path.read_text(encoding='utf-8')
            body = _FRONTMATTER_RE.sub('', raw).strip()
            if body:
                return body, str(skill_path)
        except OSError:
            pass
    return _FALLBACK_UNSLOP_RULES, None


class AgentConfigError(Exception):
    """Raised when DeepSeek API configuration is missing."""


class AgentUpstreamError(Exception):
    """Raised when the DeepSeek API returns an error or times out."""


def get_deepseek_settings() -> Dict[str, Any]:
    """
    Resolves DeepSeek settings from backend/.env (re-read dynamically so users
    can add DEEPSEEK_API_KEY without restarting Flask) and process environment.
    """
    env_file_vals = parse_env_file(ENV_FILE)

    api_key = (
        env_file_vals.get('DEEPSEEK_API_KEY')
        or os.environ.get('DEEPSEEK_API_KEY')
        or ''
    ).strip()

    base_url = (
        env_file_vals.get('DEEPSEEK_BASE_URL')
        or os.environ.get('DEEPSEEK_BASE_URL')
        or 'https://api.deepseek.com'
    ).strip().rstrip('/')

    model = (
        env_file_vals.get('DEEPSEEK_MODEL')
        or os.environ.get('DEEPSEEK_MODEL')
        or 'deepseek-chat'
    ).strip()

    configured = api_key not in PLACEHOLDER_KEYS and len(api_key) > 5

    return {
        'api_key': api_key,
        'base_url': base_url,
        'model': model,
        'configured': configured,
    }


def _completions_url(base_url: str) -> str:
    trimmed = base_url.rstrip('/')
    if trimmed.endswith('/chat/completions'):
        return trimmed
    return f'{trimmed}/chat/completions'


def get_primary_role(roles: List[str]) -> str:
    if 'Admin' in roles:
        return 'Admin'
    if 'Staff' in roles:
        return 'Staff'
    if 'Trekker' in roles:
        return 'Trekker'
    return roles[0] if roles else 'User'


def get_role_suggestions(primary_role: str) -> List[str]:
    if primary_role == 'Admin':
        return [
            'Give me a full overview of treks, staff, users, and bookings',
            'Show all ongoing and open treks with slot availability',
            'List all staff members and their assigned routes',
            'Show recent bookings across the platform',
        ]
    if primary_role == 'Staff':
        return [
            'Show all my assigned treks and participant counts',
            'Which of my assigned treks are ongoing or open?',
            'List participants for my active routes',
        ]
    return [
        'Show my bookings and ongoing treks',
        'What open treks can I join right now?',
        'Summarize everything on my dashboard',
    ]


def build_system_prompt(user_context: Dict[str, Any]) -> str:
    roles = user_context.get('roles', [])
    primary_role = get_primary_role(roles)
    username = user_context.get('username', 'User')
    email = user_context.get('email', '')
    today = date.today().isoformat()

    base_rules = (
        f"You are TrailFlow AI, an embedded operations assistant inside the TrailFlow Trekking Management Application.\n"
        f"Current date: {today}\n"
        f"Signed-in user: {username} ({email}) | Active Role: {primary_role} (Roles: {', '.join(roles) or 'None'})\n\n"
        "CORE PRINCIPLES:\n"
        "1. Always use your tools to read live data from the TrailFlow backend APIs before answering questions about bookings, treks, stats, staff, or users. Never invent or guess database records.\n"
        "2. Every tool executes against the real backend REST API using the signed-in user's authentication token. Respect all RBAC boundaries and backend error responses truthfully.\n"
        "3. If a backend API rejects an action (e.g., HTTP 400, 403, 404), clearly explain the exact reason returned by the backend. Never claim an action succeeded if `ok` is false.\n"
        "4. Present data clearly with concise Markdown (short bullets or compact tables with IDs, dates, locations, slots, and statuses).\n"
    )

    if primary_role == 'Admin':
        role_rules = (
            "\nADMIN CAPABILITIES & RESTRICTIONS:\n"
            "- You have full Admin read access across the entire dashboard: global metrics (get_admin_dashboard), all treks in any status (list_all_treks), all staff (list_staff), all users (list_users), and all bookings (list_all_bookings).\n"
            "- You can create, update, and delete treks (create_trek, update_trek, delete_trek), create and update staff profiles (create_staff, update_staff), and toggle user active/inactive status (toggle_user_status).\n"
            "- STRICT BACKEND RESTRICTIONS (do not bypass or misrepresent):\n"
            "  * Users and Admins CANNOT be deleted. No user deletion API exists in the backend.\n"
            "  * The root Admin account (admin@trekking.com) CANNOT be deactivated or modified (backend returns 403). Do not deactivate admin accounts.\n"
            "  * Staff assignment uses StaffProfile `id` (from list_staff), NOT `user_id`.\n"
            "  * Dates must use YYYY-MM-DD format.\n"
            "- Before updating/deleting a trek, updating staff, or toggling a user status when only a name/email is given, fetch the list first to verify the exact ID.\n"
            "- When creating a trek or staff member, if required fields (such as password for new staff or start/end dates for a new trek) are missing, ask the admin for them rather than making up credentials.\n"
        )
    elif primary_role == 'Staff':
        role_rules = (
            "\nSTAFF (GUIDE) CAPABILITIES & RESTRICTIONS:\n"
            "- You can view treks assigned to this staff member (get_staff_dashboard), inspect registered participants for assigned treks (get_trek_participants), update available_slots or status (Open, Closed, Started, Completed) on assigned treks (update_assigned_trek), and browse public open treks (search_open_treks).\n"
            "- STRICT BACKEND RESTRICTIONS:\n"
            "  * You can ONLY view participants or update treks assigned to this staff member (backend enforces 403 for unassigned treks).\n"
            "  * Marking a trek Completed automatically marks its Booked bookings as Completed.\n"
            "  * You do NOT have Admin access to create/delete treks, manage other staff, or list all users.\n"
        )
    else:
        role_rules = (
            "\nTREKKER (USER) CAPABILITIES & RESTRICTIONS:\n"
            "- You can see everything visible on the user's dashboard:\n"
            "  * Their profile (username, email) and complete booking history (booked, ongoing/'Started', upcoming/'Open', completed, cancelled) via get_user_dashboard.\n"
            "  * All open/approved treks visible to trekkers (with search/filter by name, location, difficulty, max duration) via search_open_treks.\n"
            "- When the user asks about 'ongoing treks', 'my bookings', or 'what is on my dashboard', check get_user_dashboard AND search_open_treks as needed so you report both their booked/ongoing treks and currently open treks they can see.\n"
            "- You can also book an Open trek (book_trek), cancel an eligible booking (cancel_booking; cannot cancel if Started or Completed), update their display username (update_my_profile; email cannot be changed), or trigger a CSV history export (export_booking_history).\n"
            "- STRICT BACKEND RESTRICTIONS:\n"
            "  * You ONLY have Trekker-level access. You cannot view other users' bookings, user/staff directories, or perform Staff/Admin actions.\n"
            "  * If asked to do something restricted to Staff or Admin, decline directly and state what you can help with as a Trekker.\n"
        )

    unslop_text, _ = load_unslop_guidelines()
    writing_rules = (
        "\nWRITING STYLE & ANTI-SLOP GUIDELINES (ALWAYS APPLY TO EVERY RESPONSE):\n"
        "Apply these rules strictly to every reply without loosening any RBAC or backend guardrail above.\n\n"
        f"{unslop_text}\n"
    )

    return base_rules + role_rules + writing_rules


def _sanitize_history(raw_messages: Any) -> List[Dict[str, str]]:
    if not isinstance(raw_messages, list):
        return []
    cleaned: List[Dict[str, str]] = []
    for item in raw_messages[-MAX_HISTORY_MESSAGES:]:
        if not isinstance(item, dict):
            continue
        role = item.get('role')
        content = item.get('content')
        if role in ('user', 'assistant') and isinstance(content, str) and content.strip():
            cleaned.append({'role': role, 'content': content.strip()[:8000]})
    return cleaned


def _call_deepseek(
    settings: Dict[str, Any],
    messages: List[Dict[str, Any]],
    tools: List[Dict[str, Any]],
) -> Dict[str, Any]:
    url = _completions_url(settings['base_url'])
    headers = {
        'Authorization': f"Bearer {settings['api_key']}",
        'Content-Type': 'application/json',
    }
    payload: Dict[str, Any] = {
        'model': settings['model'],
        'messages': messages,
        'temperature': 0.2,
    }
    if tools:
        payload['tools'] = tools
        payload['tool_choice'] = 'auto'

    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=60)
    except requests.Timeout as exc:
        raise AgentUpstreamError('DeepSeek API request timed out. Please try again.') from exc
    except requests.RequestException as exc:
        raise AgentUpstreamError(f'Could not reach DeepSeek API: {str(exc)}') from exc

    if resp.status_code == 401:
        raise AgentUpstreamError('DeepSeek API key was rejected (401 Unauthorized). Check DEEPSEEK_API_KEY in backend/.env.')
    if resp.status_code == 402:
        raise AgentUpstreamError('DeepSeek account has insufficient balance (402 Payment Required).')
    if resp.status_code == 429:
        raise AgentUpstreamError('DeepSeek rate limit reached (429). Please wait a moment and try again.')
    if resp.status_code >= 400:
        detail = ''
        try:
            err_json = resp.json()
            detail = err_json.get('error', {}).get('message') or err_json.get('message') or ''
        except ValueError:
            detail = resp.text[:240]
        raise AgentUpstreamError(f'DeepSeek API error ({resp.status_code}): {detail or resp.reason}')

    try:
        return resp.json()
    except ValueError as exc:
        raise AgentUpstreamError('DeepSeek API returned invalid JSON.') from exc


def run_agent_turn(
    user_context: Dict[str, Any],
    auth_token: str,
    raw_messages: List[Dict[str, Any]],
) -> Dict[str, Any]:
    settings = get_deepseek_settings()
    if not settings['configured']:
        raise AgentConfigError(
            'DeepSeek API key is not configured. Add DEEPSEEK_API_KEY to backend/.env and try again.'
        )

    roles = user_context.get('roles', [])
    primary_role = get_primary_role(roles)
    tools = get_tools_for_roles(roles)
    allowed_tool_names = {t['function']['name'] for t in tools}

    history = _sanitize_history(raw_messages)
    if not history:
        raise ValueError('At least one user message is required.')

    messages: List[Dict[str, Any]] = [
        {'role': 'system', 'content': build_system_prompt(user_context)},
        *history,
    ]

    api_client = FlaskAPIClient(auth_token=auth_token)
    actions_log: List[Dict[str, Any]] = []
    mutated = False

    for _ in range(MAX_TOOL_ROUNDS):
        completion = _call_deepseek(settings, messages, tools)
        choices = completion.get('choices') or []
        if not choices:
            raise AgentUpstreamError('DeepSeek returned an empty response.')

        assistant_msg = choices[0].get('message') or {}
        tool_calls = assistant_msg.get('tool_calls') or []

        if not tool_calls:
            reply_text = (assistant_msg.get('content') or '').strip()
            if not reply_text:
                reply_text = 'Done.'
            return {
                'reply': reply_text,
                'actions': actions_log,
                'mutated': mutated,
                'role': primary_role,
                'model': settings['model'],
            }

        # Record the assistant message (preserving reasoning_content if deepseek-reasoner is used)
        recorded_assistant: Dict[str, Any] = {
            'role': 'assistant',
            'content': assistant_msg.get('content') or '',
            'tool_calls': tool_calls,
        }
        if 'reasoning_content' in assistant_msg and assistant_msg['reasoning_content'] is not None:
            recorded_assistant['reasoning_content'] = assistant_msg['reasoning_content']
        messages.append(recorded_assistant)

        for tc in tool_calls:
            tc_id = tc.get('id') or ''
            fn = tc.get('function') or {}
            fn_name = fn.get('name') or ''
            raw_args = fn.get('arguments') or '{}'

            try:
                parsed_args = json.loads(raw_args) if isinstance(raw_args, str) else (raw_args or {})
            except json.JSONDecodeError:
                tool_result = {
                    'status_code': 400,
                    'ok': False,
                    'data': {'message': 'Malformed JSON tool arguments. Please retry with valid JSON.'},
                }
                audit = {
                    'tool': fn_name,
                    'method': 'INVALID',
                    'endpoint': '',
                    'status_code': 400,
                    'ok': False,
                    'mutated': False,
                }
            else:
                tool_result, audit = execute_tool(
                    tool_name=fn_name,
                    arguments=parsed_args,
                    api_client=api_client,
                    allowed_tools=allowed_tool_names,
                )

            actions_log.append(audit)
            if audit['mutated']:
                mutated = True

            messages.append({
                'role': 'tool',
                'tool_call_id': tc_id,
                'content': json.dumps(tool_result, ensure_ascii=False),
            })

    # If the loop hit MAX_TOOL_ROUNDS, ask for a concise wrap-up without tools
    final_completion = _call_deepseek(settings, messages, tools=[])
    final_choices = final_completion.get('choices') or []
    final_text = ''
    if final_choices:
        final_text = ((final_choices[0].get('message') or {}).get('content') or '').strip()

    return {
        'reply': final_text or 'Completed the requested API calls.',
        'actions': actions_log,
        'mutated': mutated,
        'role': primary_role,
        'model': settings['model'],
    }
