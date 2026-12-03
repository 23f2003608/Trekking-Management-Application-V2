from flask import Blueprint, jsonify, request
from flask_security import auth_required, current_user

from services.deepseek_agent import (
    AgentConfigError,
    AgentUpstreamError,
    get_deepseek_settings,
    get_primary_role,
    get_role_suggestions,
    run_agent_turn,
)

agent_bp = Blueprint('agent', __name__)


def _extract_user_context():
    """Extracts plain Python primitives before nested API client requests run."""
    roles = [role.name for role in current_user.roles]
    primary_role = get_primary_role(roles)
    return {
        'id': current_user.id,
        'username': current_user.username,
        'email': current_user.email,
        'roles': roles,
        'primary_role': primary_role,
    }


@agent_bp.route('/api/agent/status', methods=['GET'])
@auth_required('token')
def agent_status():
    """Returns agent readiness, model info, and RBAC-scoped prompt suggestions."""
    ctx = _extract_user_context()
    settings = get_deepseek_settings()
    return jsonify({
        'configured': settings['configured'],
        'model': settings['model'],
        'role': ctx['primary_role'],
        'roles': ctx['roles'],
        'username': ctx['username'],
        'suggestions': get_role_suggestions(ctx['primary_role']),
    }), 200


@agent_bp.route('/api/agent/chat', methods=['POST'])
@auth_required('token')
def agent_chat():
    """
    Conversational AI agent endpoint backed by DeepSeek.
    Operates strictly as an authenticated client of the existing backend APIs
    using the caller's Authentication-Token.
    """
    auth_token = request.headers.get('Authentication-Token')
    if not auth_token:
        return jsonify({'message': 'Authentication token is required.'}), 401

    user_ctx = _extract_user_context()
    data = request.get_json(silent=True) or {}

    messages = data.get('messages')
    if not messages and isinstance(data.get('message'), str) and data['message'].strip():
        messages = [{'role': 'user', 'content': data['message'].strip()}]

    if not isinstance(messages, list) or not messages:
        return jsonify({'message': 'A non-empty message or messages list is required.'}), 400

    try:
        result = run_agent_turn(
            user_context=user_ctx,
            auth_token=auth_token,
            raw_messages=messages,
        )
        return jsonify(result), 200
    except AgentConfigError as exc:
        return jsonify({'message': str(exc), 'code': 'AGENT_NOT_CONFIGURED'}), 503
    except AgentUpstreamError as exc:
        return jsonify({'message': str(exc), 'code': 'AGENT_UPSTREAM_ERROR'}), 502
    except ValueError as exc:
        return jsonify({'message': str(exc)}), 400
    except Exception as exc:
        return jsonify({'message': f'Agent execution failed: {str(exc)}'}), 500
