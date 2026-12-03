from typing import Any, Dict, List, Optional, Tuple
from flask import current_app


class FlaskAPIClient:
    """
    In-process client for the existing TrailFlow Flask REST APIs.

    Dispatches every tool call through Flask's real routing, authentication
    (@auth_required('token')), RBAC (@roles_required), validation, caching,
    and business-rule restrictions using the caller's exact auth token.
    """

    def __init__(self, auth_token: str):
        self.auth_token = auth_token

    def call(
        self,
        method: str,
        path: str,
        query_params: Optional[Dict[str, Any]] = None,
        json_body: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        clean_query = None
        if query_params:
            clean_query = {
                k: str(v)
                for k, v in query_params.items()
                if v is not None and str(v).strip() != ''
            }

        headers = {'Authentication-Token': self.auth_token}

        with current_app.test_client() as client:
            resp = client.open(
                path,
                method=method.upper(),
                query_string=clean_query or None,
                json=json_body,
                headers=headers,
            )

            data = resp.get_json(silent=True)
            if data is None:
                raw_text = resp.get_data(as_text=True).strip()
                data = {'message': raw_text or resp.status}

            return {
                'status_code': resp.status_code,
                'ok': 200 <= resp.status_code < 300,
                'data': data,
            }


def _parse_int(value: Any, field_name: str) -> Tuple[Optional[int], Optional[str]]:
    if value is None or isinstance(value, bool):
        return None, f"'{field_name}' must be an integer."
    try:
        return int(value), None
    except (TypeError, ValueError):
        return None, f"'{field_name}' must be a valid integer."


# ---------------------------------------------------------------------------
# Tool specifications mapped 1-to-1 to existing backend API endpoints
# ---------------------------------------------------------------------------

COMMON_TOOLS: List[Dict[str, Any]] = [
    {
        'type': 'function',
        'function': {
            'name': 'search_open_treks',
            'description': (
                'Browse or search treks currently visible to users (status Open or Approved) '
                'via GET /api/treks. Supports optional filters for trek name, location, '
                'difficulty (Easy, Moderate, Hard), and max duration in days.'
            ),
            'parameters': {
                'type': 'object',
                'properties': {
                    'search': {
                        'type': 'string',
                        'description': 'Substring to match against trek name.',
                    },
                    'location': {
                        'type': 'string',
                        'description': 'Substring to match against trek location or region.',
                    },
                    'difficulty': {
                        'type': 'string',
                        'enum': ['Easy', 'Moderate', 'Hard'],
                        'description': 'Filter by difficulty level.',
                    },
                    'duration': {
                        'type': 'integer',
                        'description': 'Maximum duration in days.',
                    },
                },
                'required': [],
            },
        },
    },
]

TREKKER_TOOLS: List[Dict[str, Any]] = [
    {
        'type': 'function',
        'function': {
            'name': 'get_user_dashboard',
            'description': (
                'Fetch the logged-in trekker dashboard via GET /api/user/dashboard. '
                'Returns username, email, and complete booking history (booking_id, trek_id, '
                'trek_name, location, start_date, end_date, booking_date, booking_status, '
                'and trek_status including Open, Started/ongoing, Completed, Closed).'
            ),
            'parameters': {
                'type': 'object',
                'properties': {},
                'required': [],
            },
        },
    },
    {
        'type': 'function',
        'function': {
            'name': 'book_trek',
            'description': (
                'Book a spot on an Open trek for the current trekker via POST /api/bookings. '
                'Backend enforces: trek must exist, trek status must be Open, user must not '
                'already have a booking for the trek, and available_slots must be > 0.'
            ),
            'parameters': {
                'type': 'object',
                'properties': {
                    'trek_id': {
                        'type': 'integer',
                        'description': 'ID of the trek to book.',
                    },
                },
                'required': ['trek_id'],
            },
        },
    },
    {
        'type': 'function',
        'function': {
            'name': 'cancel_booking',
            'description': (
                'Cancel one of the current trekker bookings via POST /api/bookings/<booking_id>/cancel. '
                'Backend enforces: booking must belong to the current user, cannot already be '
                'Cancelled, and the trek must not have Started or Completed.'
            ),
            'parameters': {
                'type': 'object',
                'properties': {
                    'booking_id': {
                        'type': 'integer',
                        'description': 'ID of the booking to cancel.',
                    },
                },
                'required': ['booking_id'],
            },
        },
    },
    {
        'type': 'function',
        'function': {
            'name': 'update_my_profile',
            'description': (
                'Update the current trekker display username via PUT /api/user/profile. '
                'Email cannot be changed. Backend enforces username uniqueness.'
            ),
            'parameters': {
                'type': 'object',
                'properties': {
                    'username': {
                        'type': 'string',
                        'description': 'New display username.',
                    },
                },
                'required': ['username'],
            },
        },
    },
    {
        'type': 'function',
        'function': {
            'name': 'export_booking_history',
            'description': (
                'Trigger an asynchronous CSV export of the current trekker booking history '
                'emailed to their registered email via POST /api/user/export-history.'
            ),
            'parameters': {
                'type': 'object',
                'properties': {},
                'required': [],
            },
        },
    },
]

STAFF_TOOLS: List[Dict[str, Any]] = [
    {
        'type': 'function',
        'function': {
            'name': 'get_staff_dashboard',
            'description': (
                'Fetch all treks assigned to the logged-in staff member via GET /api/staff/dashboard, '
                'including id, name, location, difficulty, slots_left, status, start_date, end_date, '
                'and registered_participants_count.'
            ),
            'parameters': {
                'type': 'object',
                'properties': {},
                'required': [],
            },
        },
    },
    {
        'type': 'function',
        'function': {
            'name': 'get_trek_participants',
            'description': (
                'Fetch all registered participants (booking_id, user_id, username, email, '
                'booking_date, status) for a trek assigned to the current staff member via '
                'GET /api/staff/treks/<trek_id>/participants. Denied (403) if not assigned.'
            ),
            'parameters': {
                'type': 'object',
                'properties': {
                    'trek_id': {
                        'type': 'integer',
                        'description': 'ID of the assigned trek.',
                    },
                },
                'required': ['trek_id'],
            },
        },
    },
    {
        'type': 'function',
        'function': {
            'name': 'update_assigned_trek',
            'description': (
                'Update available_slots and/or status of a trek assigned to the current staff '
                'member via PUT /api/staff/treks/<trek_id>. Allowed statuses: Open, Closed, '
                'Started, Completed (marking Completed marks Booked bookings as Completed). '
                'Denied (403) if the trek is not assigned to this staff member.'
            ),
            'parameters': {
                'type': 'object',
                'properties': {
                    'trek_id': {
                        'type': 'integer',
                        'description': 'ID of the assigned trek to update.',
                    },
                    'available_slots': {
                        'type': 'integer',
                        'description': 'Updated number of available slots.',
                    },
                    'status': {
                        'type': 'string',
                        'enum': ['Open', 'Closed', 'Started', 'Completed'],
                        'description': 'Updated trek status.',
                    },
                },
                'required': ['trek_id'],
            },
        },
    },
]

ADMIN_TOOLS: List[Dict[str, Any]] = [
    {
        'type': 'function',
        'function': {
            'name': 'get_admin_dashboard',
            'description': (
                'Fetch global admin dashboard metrics (total_users, total_treks, total_staff, '
                'total_bookings), recent_treks, and all treks via GET /api/admin/dashboard.'
            ),
            'parameters': {
                'type': 'object',
                'properties': {},
                'required': [],
            },
        },
    },
    {
        'type': 'function',
        'function': {
            'name': 'list_all_treks',
            'description': (
                'List all treks across all statuses (Pending, Approved, Open, Closed, Started, '
                'Completed) with slots, dates, and assigned staff via GET /api/admin/treks.'
            ),
            'parameters': {
                'type': 'object',
                'properties': {},
                'required': [],
            },
        },
    },
    {
        'type': 'function',
        'function': {
            'name': 'create_trek',
            'description': (
                'Create a new trek route via POST /api/admin/treks. Dates must be YYYY-MM-DD. '
                'staff_id is the StaffProfile id from list_staff (optional).'
            ),
            'parameters': {
                'type': 'object',
                'properties': {
                    'name': {'type': 'string', 'description': 'Name of the trek route.'},
                    'location': {'type': 'string', 'description': 'Location or region.'},
                    'difficulty': {
                        'type': 'string',
                        'enum': ['Easy', 'Moderate', 'Hard'],
                        'description': 'Trek difficulty.',
                    },
                    'duration': {'type': 'integer', 'description': 'Duration in days.'},
                    'start_date': {'type': 'string', 'description': 'Start date in YYYY-MM-DD format.'},
                    'end_date': {'type': 'string', 'description': 'End date in YYYY-MM-DD format.'},
                    'total_slots': {'type': 'integer', 'description': 'Total participant capacity.'},
                    'available_slots': {'type': 'integer', 'description': 'Initial open slots.'},
                    'status': {
                        'type': 'string',
                        'enum': ['Pending', 'Approved', 'Open', 'Closed', 'Started', 'Completed'],
                        'description': 'Initial status (default Pending).',
                    },
                    'staff_id': {
                        'type': ['integer', 'null'],
                        'description': 'Optional StaffProfile id to assign as lead.',
                    },
                },
                'required': ['name', 'location', 'difficulty', 'duration', 'start_date', 'end_date'],
            },
        },
    },
    {
        'type': 'function',
        'function': {
            'name': 'update_trek',
            'description': (
                'Update any fields of an existing trek (name, location, difficulty, duration, '
                'available_slots, total_slots, status, staff_id, start_date, end_date) via '
                'PUT /api/admin/treks/<trek_id>. Only supplied fields are changed.'
            ),
            'parameters': {
                'type': 'object',
                'properties': {
                    'trek_id': {'type': 'integer', 'description': 'ID of the trek to update.'},
                    'name': {'type': 'string'},
                    'location': {'type': 'string'},
                    'difficulty': {'type': 'string', 'enum': ['Easy', 'Moderate', 'Hard']},
                    'duration': {'type': 'integer'},
                    'available_slots': {'type': 'integer'},
                    'total_slots': {'type': 'integer'},
                    'status': {
                        'type': 'string',
                        'enum': ['Pending', 'Approved', 'Open', 'Closed', 'Started', 'Completed'],
                    },
                    'staff_id': {
                        'type': ['integer', 'null'],
                        'description': 'StaffProfile id to assign, or null to unassign.',
                    },
                    'start_date': {'type': 'string', 'description': 'YYYY-MM-DD'},
                    'end_date': {'type': 'string', 'description': 'YYYY-MM-DD'},
                },
                'required': ['trek_id'],
            },
        },
    },
    {
        'type': 'function',
        'function': {
            'name': 'delete_trek',
            'description': 'Delete a trek route by trek_id via DELETE /api/admin/treks/<trek_id>.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'trek_id': {'type': 'integer', 'description': 'ID of the trek to delete.'},
                },
                'required': ['trek_id'],
            },
        },
    },
    {
        'type': 'function',
        'function': {
            'name': 'list_staff',
            'description': (
                'List all staff profiles with staff id, user_id, name, contact_details, status, '
                'username, email, is_active, and assigned_treks via GET /api/admin/staff.'
            ),
            'parameters': {
                'type': 'object',
                'properties': {},
                'required': [],
            },
        },
    },
    {
        'type': 'function',
        'function': {
            'name': 'create_staff',
            'description': (
                'Create a new Staff user account and StaffProfile via POST /api/admin/staff. '
                'Backend enforces unique email and username.'
            ),
            'parameters': {
                'type': 'object',
                'properties': {
                    'email': {'type': 'string', 'description': 'Unique staff email address.'},
                    'username': {'type': 'string', 'description': 'Unique staff username.'},
                    'password': {'type': 'string', 'description': 'Initial password for the staff account.'},
                    'name': {'type': 'string', 'description': 'Full display name of the staff member.'},
                    'contact_details': {'type': 'string', 'description': 'Optional phone or contact details.'},
                },
                'required': ['email', 'username', 'password', 'name'],
            },
        },
    },
    {
        'type': 'function',
        'function': {
            'name': 'update_staff',
            'description': (
                'Update a staff profile name and/or contact_details via PUT /api/admin/staff/<staff_id>. '
                'Uses StaffProfile id (from list_staff), not user_id.'
            ),
            'parameters': {
                'type': 'object',
                'properties': {
                    'staff_id': {'type': 'integer', 'description': 'StaffProfile ID to update.'},
                    'name': {'type': 'string', 'description': 'Updated staff name.'},
                    'contact_details': {'type': 'string', 'description': 'Updated contact details.'},
                },
                'required': ['staff_id'],
            },
        },
    },
    {
        'type': 'function',
        'function': {
            'name': 'list_users',
            'description': (
                'List all registered users (id, username, email, is_active, role) '
                'via GET /api/admin/users.'
            ),
            'parameters': {
                'type': 'object',
                'properties': {},
                'required': [],
            },
        },
    },
    {
        'type': 'function',
        'function': {
            'name': 'toggle_user_status',
            'description': (
                'Toggle a user active/inactive (ban/reinstate) status via '
                'POST /api/admin/users/<user_id>/toggle-status. Backend forbids modifying '
                'the root admin (admin@trekking.com) with 403. Users and admins cannot be deleted.'
            ),
            'parameters': {
                'type': 'object',
                'properties': {
                    'user_id': {'type': 'integer', 'description': 'User ID whose active status will be toggled.'},
                },
                'required': ['user_id'],
            },
        },
    },
    {
        'type': 'function',
        'function': {
            'name': 'list_all_bookings',
            'description': (
                'List all bookings across the platform (id, trek_name, trekker_name, '
                'trekker_email, booking_date, status) via GET /api/admin/bookings.'
            ),
            'parameters': {
                'type': 'object',
                'properties': {},
                'required': [],
            },
        },
    },
]

MUTATING_TOOLS = {
    'book_trek',
    'cancel_booking',
    'update_my_profile',
    'export_booking_history',
    'update_assigned_trek',
    'create_trek',
    'update_trek',
    'delete_trek',
    'create_staff',
    'update_staff',
    'toggle_user_status',
}


def get_tools_for_roles(roles: List[str]) -> List[Dict[str, Any]]:
    """Returns RBAC-filtered tool definitions for the authenticated user's roles."""
    tools: List[Dict[str, Any]] = []
    seen = set()

    def _extend(tool_list: List[Dict[str, Any]]) -> None:
        for tool in tool_list:
            name = tool['function']['name']
            if name not in seen:
                seen.add(name)
                tools.append(tool)

    if 'Admin' in roles:
        _extend(ADMIN_TOOLS)
    if 'Staff' in roles:
        _extend(STAFF_TOOLS)
    if 'Trekker' in roles:
        _extend(TREKKER_TOOLS)

    _extend(COMMON_TOOLS)
    return tools


def execute_tool(
    tool_name: str,
    arguments: Dict[str, Any],
    api_client: FlaskAPIClient,
    allowed_tools: set,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """
    Executes an allowed tool by calling the real Flask API endpoint as a client.
    Returns (tool_result_for_llm, audit_action_entry).
    """
    if tool_name not in allowed_tools:
        err = {
            'status_code': 403,
            'ok': False,
            'data': {'message': f"Action '{tool_name}' is not permitted for your role."},
        }
        return err, {
            'tool': tool_name,
            'method': 'DENIED',
            'endpoint': '',
            'status_code': 403,
            'ok': False,
            'mutated': False,
        }

    args = arguments if isinstance(arguments, dict) else {}

    def _error(msg: str, endpoint: str = '', method: str = 'INVALID') -> Tuple[Dict[str, Any], Dict[str, Any]]:
        res = {'status_code': 400, 'ok': False, 'data': {'message': msg}}
        return res, {
            'tool': tool_name,
            'method': method,
            'endpoint': endpoint,
            'status_code': 400,
            'ok': False,
            'mutated': False,
        }

    method = 'GET'
    endpoint = ''
    query_params = None
    json_body = None

    # ---- Common ----
    if tool_name == 'search_open_treks':
        method, endpoint = 'GET', '/api/treks'
        query_params = {
            'search': args.get('search'),
            'location': args.get('location'),
            'difficulty': args.get('difficulty'),
            'duration': args.get('duration'),
        }

    # ---- Trekker ----
    elif tool_name == 'get_user_dashboard':
        method, endpoint = 'GET', '/api/user/dashboard'

    elif tool_name == 'book_trek':
        trek_id, err = _parse_int(args.get('trek_id'), 'trek_id')
        if err:
            return _error(err, '/api/bookings', 'POST')
        method, endpoint = 'POST', '/api/bookings'
        json_body = {'trek_id': trek_id}

    elif tool_name == 'cancel_booking':
        booking_id, err = _parse_int(args.get('booking_id'), 'booking_id')
        if err:
            return _error(err, '/api/bookings/<id>/cancel', 'POST')
        method, endpoint = 'POST', f'/api/bookings/{booking_id}/cancel'

    elif tool_name == 'update_my_profile':
        username = (args.get('username') or '').strip()
        if not username:
            return _error("'username' is required.", '/api/user/profile', 'PUT')
        method, endpoint = 'PUT', '/api/user/profile'
        json_body = {'username': username}

    elif tool_name == 'export_booking_history':
        method, endpoint = 'POST', '/api/user/export-history'

    # ---- Staff ----
    elif tool_name == 'get_staff_dashboard':
        method, endpoint = 'GET', '/api/staff/dashboard'

    elif tool_name == 'get_trek_participants':
        trek_id, err = _parse_int(args.get('trek_id'), 'trek_id')
        if err:
            return _error(err, '/api/staff/treks/<id>/participants', 'GET')
        method, endpoint = 'GET', f'/api/staff/treks/{trek_id}/participants'

    elif tool_name == 'update_assigned_trek':
        trek_id, err = _parse_int(args.get('trek_id'), 'trek_id')
        if err:
            return _error(err, '/api/staff/treks/<id>', 'PUT')
        payload: Dict[str, Any] = {}
        if 'available_slots' in args and args['available_slots'] is not None:
            slots, serr = _parse_int(args['available_slots'], 'available_slots')
            if serr:
                return _error(serr, f'/api/staff/treks/{trek_id}', 'PUT')
            payload['available_slots'] = slots
        if 'status' in args and args['status'] is not None:
            payload['status'] = args['status']
        if not payload:
            return _error("Provide at least 'available_slots' or 'status' to update.", f'/api/staff/treks/{trek_id}', 'PUT')
        method, endpoint = 'PUT', f'/api/staff/treks/{trek_id}'
        json_body = payload

    # ---- Admin ----
    elif tool_name == 'get_admin_dashboard':
        method, endpoint = 'GET', '/api/admin/dashboard'

    elif tool_name == 'list_all_treks':
        method, endpoint = 'GET', '/api/admin/treks'

    elif tool_name == 'create_trek':
        method, endpoint = 'POST', '/api/admin/treks'
        payload = {}
        for key in (
            'name',
            'location',
            'difficulty',
            'duration',
            'start_date',
            'end_date',
            'total_slots',
            'available_slots',
            'status',
            'staff_id',
        ):
            if key in args and args[key] is not None:
                payload[key] = args[key]
        json_body = payload

    elif tool_name == 'update_trek':
        trek_id, err = _parse_int(args.get('trek_id'), 'trek_id')
        if err:
            return _error(err, '/api/admin/treks/<id>', 'PUT')
        payload = {}
        for key in (
            'name',
            'location',
            'difficulty',
            'duration',
            'available_slots',
            'total_slots',
            'status',
            'start_date',
            'end_date',
        ):
            if key in args and args[key] is not None:
                payload[key] = args[key]
        if 'staff_id' in args:
            # Explicitly allow null to unassign staff
            payload['staff_id'] = args['staff_id']
        if not payload:
            return _error('No fields provided to update.', f'/api/admin/treks/{trek_id}', 'PUT')
        method, endpoint = 'PUT', f'/api/admin/treks/{trek_id}'
        json_body = payload

    elif tool_name == 'delete_trek':
        trek_id, err = _parse_int(args.get('trek_id'), 'trek_id')
        if err:
            return _error(err, '/api/admin/treks/<id>', 'DELETE')
        method, endpoint = 'DELETE', f'/api/admin/treks/{trek_id}'

    elif tool_name == 'list_staff':
        method, endpoint = 'GET', '/api/admin/staff'

    elif tool_name == 'create_staff':
        method, endpoint = 'POST', '/api/admin/staff'
        payload = {}
        for key in ('email', 'username', 'password', 'name', 'contact_details'):
            if key in args and args[key] is not None:
                payload[key] = args[key]
        json_body = payload

    elif tool_name == 'update_staff':
        staff_id, err = _parse_int(args.get('staff_id'), 'staff_id')
        if err:
            return _error(err, '/api/admin/staff/<id>', 'PUT')
        payload = {}
        for key in ('name', 'contact_details'):
            if key in args and args[key] is not None:
                payload[key] = args[key]
        if not payload:
            return _error("Provide 'name' or 'contact_details' to update.", f'/api/admin/staff/{staff_id}', 'PUT')
        method, endpoint = 'PUT', f'/api/admin/staff/{staff_id}'
        json_body = payload

    elif tool_name == 'list_users':
        method, endpoint = 'GET', '/api/admin/users'

    elif tool_name == 'toggle_user_status':
        user_id, err = _parse_int(args.get('user_id'), 'user_id')
        if err:
            return _error(err, '/api/admin/users/<id>/toggle-status', 'POST')
        method, endpoint = 'POST', f'/api/admin/users/{user_id}/toggle-status'

    elif tool_name == 'list_all_bookings':
        method, endpoint = 'GET', '/api/admin/bookings'

    else:
        return _error(f"Unknown tool '{tool_name}'.")

    result = api_client.call(
        method=method,
        path=endpoint,
        query_params=query_params,
        json_body=json_body,
    )

    audit_entry = {
        'tool': tool_name,
        'method': method,
        'endpoint': endpoint,
        'status_code': result['status_code'],
        'ok': result['ok'],
        'mutated': bool(result['ok'] and tool_name in MUTATING_TOOLS),
    }
    return result, audit_entry
