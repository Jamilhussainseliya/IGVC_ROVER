"""Audit Phase 00 artifacts without devices, installs or robot execution."""
from __future__ import annotations

import argparse
import ast
import copy
import csv
import hashlib
import json
import os
from pathlib import Path
import re
from urllib.parse import unquote

import yaml


ROOT = Path(__file__).resolve().parents[1]
PACKAGES = (
    'aegis_interfaces', 'aegis_description', 'aegis_hardware', 'aegis_sensors',
    'aegis_control', 'aegis_safety', 'aegis_localization', 'aegis_perception',
    'aegis_navigation', 'aegis_mission', 'aegis_manipulation', 'aegis_simulation',
    'aegis_diagnostics', 'aegis_bringup', 'aegis_test_support',
)
MODULES = (
    'contracts', 'acquisition', 'calibration', 'preprocessing', 'traversability',
    'traffic', 'parking', 'fiducials', 'objects', 'dynamic_obstacles',
)
ROOT_FILES = (
    'AGENTS.md', 'README.md', 'REQUIREMENTS.md', 'ARCHITECTURE.md', 'PLANS.md',
    'HARDWARE.md', 'TEST_PLAN.md', 'DEVELOPMENT_LOG.md', '.gitignore',
)
REQUIRED_DIRS = (
    'docs/decisions', 'docs/interfaces', 'docs/verification', 'docs/competition',
    'perception_core', 'ros2_ws/src', 'firmware', 'simulation', 'config', 'tests',
    'tools', 'data',
)
PHASES = {f'{i:02d}' for i in range(15)} | {f'B{i:02d}' for i in range(10)}
EVIDENCE = {'DOCUMENT', 'MOCK', 'SIMULATION', 'REPLAY', 'PHYSICAL'}
OUTPUTS = {
    'docs/verification/phase00_validation.json',
    'docs/verification/phase00_report.md', 'docs/verification/project_tree.txt',
}
DISABLED = {'operational', 'launchable', 'connect_devices', 'actuation_allowed'}
SAFETY_TRUE = {
    'supervisor_required', 'mcu_watchdog_required', 'independent_estop_required',
    'require_explicit_arm', 'original_intent_expiry_required',
}
PHYSICAL_LIMITS = {
    'command_timeout_s', 'permit_timeout_s', 'maximum_linear_speed_mps',
    'maximum_angular_speed_radps', 'maximum_tilt_rad',
}
HARDWARE_NULLS = {
    'controller_revision', 'controller_channel_count', 'motor_topology',
    'steering_mechanism', 'motor_rated_current_a', 'motor_stall_current_a',
    'encoder_counts_per_wheel_revolution', 'encoder_max_count_rate_hz',
    'wheel_radius_m', 'effective_track_width_m', 'robot_footprint_m',
    'suspension_geometry', 'payload_kg', 'webcam_model', 'webcam_video_format',
    'webcam_resolution', 'webcam_frame_rate_hz', 'lidar_driver_revision',
    'lidar_serial_settings', 'imu_mounting_orientation', 'imu_calibration_id',
    'ultrasonic_models_and_interfaces', 'estop_circuit_reference',
    'incline_hold_method', 'edge_protection_method', 'gripper_calibration_id',
    'grasp_verification_method', 'pin_assignments',
}


class UniqueKeyLoader(yaml.SafeLoader):
    """Safe YAML with duplicate mapping keys rejected."""


def unique_mapping(loader, node, deep=False):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in result:
            raise ValueError(f'duplicate YAML key: {key}')
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


UniqueKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping,
)


def yaml_load(text):
    return yaml.load(text, Loader=UniqueKeyLoader)


def load_yaml(relative):
    return yaml_load((ROOT / relative).read_text(encoding='utf-8'))


def fields(value, expected, label):
    if not isinstance(value, dict):
        return [f'{label}: expected mapping']
    actual = set(value)
    return ([f'{label}: missing {sorted(expected - actual)}'] if expected - actual else []) + (
        [f'{label}: unexpected {sorted(actual - expected)}'] if actual - expected else []
    )


def validate_common(data):
    expected = {'schema_version', 'kind', 'project', 'phase', 'network_required', 'safety'} | DISABLED
    errors = fields(data, expected, 'common')
    if not isinstance(data, dict):
        return errors
    for key, value in [('schema_version', 1), ('kind', 'defaults'), ('project', 'AegisDrive'), ('phase', '00')]:
        if data.get(key) != value or type(data.get(key)) is not type(value):
            errors.append(f'common.{key}: expected {value!r}')
    for key in DISABLED | {'network_required'}:
        if data.get(key) is not False:
            errors.append(f'common.{key}: must be false')
    safety = data.get('safety')
    errors += fields(safety, SAFETY_TRUE | PHYSICAL_LIMITS | {'automatic_fault_rearm', 'default_estop_state'}, 'safety')
    if isinstance(safety, dict):
        for key in SAFETY_TRUE:
            if safety.get(key) is not True:
                errors.append(f'safety.{key}: must be true')
        if safety.get('automatic_fault_rearm') is not False:
            errors.append('safety.automatic_fault_rearm: must be false')
        if safety.get('default_estop_state') != 'UNKNOWN':
            errors.append('safety.default_estop_state: must be UNKNOWN')
        for key in PHYSICAL_LIMITS:
            if safety.get(key) is not None:
                errors.append(f'safety.{key}: unverified physical limit must be null')
    return errors


def validate_profile(data, backend):
    expected = {'schema_version', 'kind', 'extends', 'backend', 'settings_status', 'use_sim_time'} | DISABLED
    if backend == 'replay':
        expected.add('actuator_backend')
    if backend == 'hardware':
        expected.add('hardware')
    errors = fields(data, expected, backend)
    if not isinstance(data, dict):
        return errors
    constants = [('schema_version', 1), ('kind', 'profile'), ('extends', '../common.yaml'),
                 ('backend', backend), ('settings_status', 'documentation_only')]
    for key, value in constants:
        if data.get(key) != value or type(data.get(key)) is not type(value):
            errors.append(f'{backend}.{key}: expected {value!r}')
    for key in DISABLED:
        if data.get(key) is not False:
            errors.append(f'{backend}.{key}: must be false')
    if data.get('use_sim_time') is not (backend != 'hardware'):
        errors.append(f'{backend}.use_sim_time: clock domain mismatch')
    if backend == 'replay' and data.get('actuator_backend') != 'disconnected':
        errors.append('replay.actuator_backend: must be disconnected')
    if backend == 'hardware':
        hardware = data.get('hardware')
        errors += fields(hardware, HARDWARE_NULLS | {'verified', 'declared_motor_count'}, 'hardware')
        if isinstance(hardware, dict):
            if hardware.get('verified') is not False:
                errors.append('hardware.verified: must be false')
            if type(hardware.get('declared_motor_count')) is not int or hardware.get('declared_motor_count') != 6:
                errors.append('hardware.declared_motor_count: provisional inventory must be six')
            for key in HARDWARE_NULLS:
                if hardware.get(key) is not None:
                    errors.append(f'hardware.{key}: unverified value must be null')
    return errors


def project_files():
    result = []
    for directory, dirs, names in os.walk(ROOT, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in {'.git', '__pycache__', '.venv', '.venv-win', '.venv-linux'})
        for name in sorted(names):
            result.append(Path(directory) / name)
    return result


def check_scaffold():
    errors = []
    for relative in ROOT_FILES:
        if not (ROOT / relative).is_file():
            errors.append(f'missing root file: {relative}')
    for relative in REQUIRED_DIRS:
        if not (ROOT / relative).is_dir():
            errors.append(f'missing directory: {relative}')
    for package in PACKAGES:
        if not (ROOT / 'ros2_ws/src' / package / 'README.md').is_file():
            errors.append(f'missing package reservation: {package}')
    actual = {p.name for p in (ROOT / 'ros2_ws/src').glob('aegis_*') if p.is_dir()}
    if actual != set(PACKAGES):
        errors.append('reserved ROS package set differs from architecture')
    for module in MODULES:
        if not (ROOT / 'perception_core' / module / 'README.md').is_file():
            errors.append(f'missing vision reservation: {module}')
    for prefix in ['ros2_ws/src', 'perception_core', 'firmware']:
        for path in (ROOT / prefix).rglob('*'):
            if path.is_file() and path.name not in {'README.md', '.gitkeep'}:
                errors.append(f'operational/undeclared file in reserved area: {path.relative_to(ROOT)}')
    return errors


def check_traceability():
    errors = []
    text = (ROOT / 'REQUIREMENTS.md').read_text(encoding='utf-8')
    defined = re.findall(r'^\|\s*((?:POC|FIN|OPT|ENG|PROC)-\d{3})\s*\|', text, re.M)
    if len(defined) != len(set(defined)) or len(defined) != 43:
        errors.append('requirement definitions are duplicated or differ from approved 43-record baseline')
    catalog = load_yaml('docs/verification/test_catalog.yaml')
    if catalog.get('schema_version') != 1 or catalog.get('definitions_only') is not True:
        errors.append('test catalog must be versioned definitions only')
    tests = catalog.get('tests', [])
    test_map = {}
    for test in tests:
        errors += fields(test, {'id', 'phase', 'evidence_class', 'procedure', 'acceptance'}, 'test definition')
        identifier = test.get('id', '')
        if identifier in test_map or not re.fullmatch(r'T(?:B)?\d{2}-\d{3}', identifier):
            errors.append(f'duplicate/invalid test ID: {identifier}')
        test_map[identifier] = test
        if test.get('phase') not in PHASES or test.get('evidence_class') not in EVIDENCE:
            errors.append(f'invalid phase/evidence: {identifier}')
        if not test.get('procedure') or not test.get('acceptance'):
            errors.append(f'missing procedure/acceptance: {identifier}')
        expected_phase = identifier.split('-')[0][1:]
        if test.get('phase') != expected_phase:
            errors.append(f'test ID/phase mismatch: {identifier}')
    if len(tests) != 44:
        errors.append('test catalog differs from approved 44-definition Phase 00 baseline')
    with (ROOT / 'docs/verification/requirements_to_tests.csv').open(encoding='utf-8', newline='') as handle:
        reader = csv.DictReader(handle)
        expected_columns = {'requirement_id', 'priority', 'owner_track', 'phases', 'components', 'test_ids', 'planned_evidence', 'evidence_reference'}
        if set(reader.fieldnames or []) != expected_columns:
            errors.append('traceability CSV columns mismatch')
        rows = list(reader)
    mapped = [row['requirement_id'] for row in rows]
    if len(mapped) != len(set(mapped)) or set(mapped) != set(defined):
        errors.append('matrix must contain exactly one row per defined requirement')
    used_tests = set()
    for row in rows:
        identifier = row['requirement_id']
        refs = row['test_ids'].split(';')
        if not refs or any(ref not in test_map for ref in refs):
            errors.append(f'{identifier}: undefined/missing tests')
            continue
        used_tests.update(refs)
        if len(refs) != len(set(refs)):
            errors.append(f'{identifier}: duplicate test references')
        selected = [test_map[ref] for ref in refs]
        if set(row['phases'].split(';')) != {test['phase'] for test in selected}:
            errors.append(f'{identifier}: phase mapping differs from tests')
        if set(row['planned_evidence'].split(';')) != {test['evidence_class'] for test in selected}:
            errors.append(f'{identifier}: evidence mapping differs from tests')
        if row['owner_track'] not in {'A', 'B', 'A+B'} or row['priority'] not in {'CORE', 'POC', 'FINALE', 'OPTIONAL', 'PROCESS'}:
            errors.append(f'{identifier}: invalid owner/priority')
        for component in row['components'].split(';'):
            path = ROOT / ('ros2_ws/src/' + component if component.startswith('aegis_') else component)
            if not path.is_dir():
                errors.append(f'{identifier}: missing component {component}')
        if row['evidence_reference'] and not (ROOT / row['evidence_reference']).is_file():
            errors.append(f'{identifier}: invalid evidence reference')
    if used_tests != set(test_map):
        errors.append(f'unmapped tests: {sorted(set(test_map) - used_tests)}')
    required_phases = PHASES - {'B00'}
    if {test['phase'] for test in tests} != required_phases:
        errors.append('every core phase and B01-B09 must have test definitions')
    return errors


def check_decisions():
    errors = []
    register = load_yaml('docs/decisions/register.yaml')
    records = register.get('decisions', [])
    by_id = {}
    expected_fields = {'id', 'title', 'status', 'owner_track', 'blocking_gate', 'required_evidence', 'decision_or_question', 'evidence_refs', 'physical_verified'}
    for decision in records:
        errors += fields(decision, expected_fields, 'decision')
        identifier = decision.get('id', '')
        if identifier in by_id or not re.fullmatch(r'ADR-\d{3}', identifier):
            errors.append(f'duplicate/invalid decision: {identifier}')
        by_id[identifier] = decision
        if decision.get('status') not in {'OPEN', 'APPROVED_DESIGN'} or decision.get('blocking_gate') not in PHASES:
            errors.append(f'invalid status/gate: {identifier}')
        if decision.get('owner_track') not in {'A', 'B', 'A+B'} or decision.get('required_evidence') not in EVIDENCE:
            errors.append(f'invalid owner/evidence: {identifier}')
        if decision.get('physical_verified') is not False:
            errors.append(f'Phase 00 cannot assert physical verification: {identifier}')
        if decision.get('status') == 'APPROVED_DESIGN' and not decision.get('evidence_refs'):
            errors.append(f'missing design approval reference: {identifier}')
    if set(by_id) != {f'ADR-{i:03d}' for i in range(1, 28)}:
        errors.append('decision set must be ADR-001 through ADR-027')
    for i in range(3, 16):
        if by_id.get(f'ADR-{i:03d}', {}).get('status') != 'OPEN':
            errors.append(f'required hardware decision must remain OPEN: ADR-{i:03d}')
    for path in project_files():
        if path.suffix == '.md':
            for reference in re.findall(r'ADR-\d{3}', path.read_text(encoding='utf-8')):
                if reference not in by_id:
                    errors.append(f'{path.relative_to(ROOT)}: undefined {reference}')
    return errors


def check_configs():
    errors = validate_common(load_yaml('config/common.yaml'))
    actual = {p.stem for p in (ROOT / 'config/profiles').glob('*.yaml')}
    if actual != {'mock', 'sim', 'replay', 'hardware'}:
        errors.append('exactly four backend profiles required')
    for backend in ['mock', 'sim', 'replay', 'hardware']:
        profile = load_yaml(f'config/profiles/{backend}.yaml')
        errors += validate_profile(profile, backend)
        if isinstance(profile, dict) and isinstance(profile.get('extends'), str):
            parent = (ROOT / 'config/profiles' / profile['extends']).resolve()
            if parent != (ROOT / 'config/common.yaml').resolve():
                errors.append(f'{backend}: invalid defaults path')
    # Parse every YAML artifact, not just the five configuration templates.
    for path in project_files():
        if path.suffix in {'.yaml', '.yml'}:
            yaml_load(path.read_text(encoding='utf-8'))
    return errors


def negative_probes():
    probes = []
    common = load_yaml('config/common.yaml')
    for flag in sorted(DISABLED):
        changed = copy.deepcopy(common)
        changed[flag] = True
        probes.append((f'reject enabled {flag}', bool(validate_common(changed))))
    changed = copy.deepcopy(common)
    changed['safety']['mcu_watchdog_required'] = False
    probes.append(('reject disabled watchdog', bool(validate_common(changed))))
    changed = copy.deepcopy(common)
    changed['safety']['command_timeout_s'] = 1.0
    probes.append(('reject finalized physical timeout', bool(validate_common(changed))))
    changed = copy.deepcopy(common)
    changed['schema_version'] = True
    probes.append(('reject boolean schema version', bool(validate_common(changed))))
    changed = load_yaml('config/profiles/replay.yaml')
    changed['actuator_backend'] = 'hardware'
    probes.append(('reject replay actuator coupling', bool(validate_profile(changed, 'replay'))))
    changed = load_yaml('config/profiles/hardware.yaml')
    changed['hardware']['verified'] = True
    probes.append(('reject unearned physical verification', bool(validate_profile(changed, 'hardware'))))
    changed = load_yaml('config/profiles/hardware.yaml')
    changed['hardware']['pin_assignments'] = {'unverified': True}
    probes.append(('reject unverified pin assignment', bool(validate_profile(changed, 'hardware'))))
    changed = load_yaml('config/profiles/sim.yaml')
    changed['use_sim_time'] = False
    probes.append(('reject incorrect simulated clock', bool(validate_profile(changed, 'sim'))))
    rejected = False
    try:
        yaml_load('key: 1\nkey: 2\n')
    except ValueError:
        rejected = True
    probes.append(('reject duplicate YAML keys', rejected))
    return probes


def check_documents():
    errors = []
    for path in project_files():
        if path.suffix != '.md':
            continue
        text = path.read_text(encoding='utf-8')
        for match in re.finditer(r'!?\[[^\]]*\]\(([^)]+)\)', text):
            link = match.group(1).strip().strip('<>')
            if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', link) or link.startswith('#'):
                continue
            target = unquote(link.split('#', 1)[0])
            if target and not (path.parent / target).exists():
                errors.append(f'{path.relative_to(ROOT)}: broken local link {link}')
    plan = (ROOT / 'PLANS.md').read_text(encoding='utf-8')
    for token in ['Track A', 'Track B', 'Python 3.14', 'Phase 01', 'PoC']:
        if token not in plan:
            errors.append(f'plan missing {token}')
    for phase in sorted(PHASES):
        if not re.search(r'^\|\s*' + re.escape(phase) + r'(?:\s|\|)', plan, re.M):
            errors.append(f'plan missing phase gate {phase}')
    architecture = (ROOT / 'ARCHITECTURE.md').read_text(encoding='utf-8')
    for package in PACKAGES:
        if package not in architecture:
            errors.append(f'architecture missing package {package}')
    ast.parse(Path(__file__).read_text(encoding='utf-8'), filename=str(Path(__file__)))
    return errors


def audit():
    checks = []
    for identifier, name, function in [
        ('T00-001', 'Scaffold and non-operational reservations', check_scaffold),
        ('T00-002', 'Requirements and test traceability', check_traceability),
        ('T00-002', 'Decision register and hardware unknowns', check_decisions),
        ('T00-003', 'YAML templates and safety invariants', check_configs),
        ('T00-004', 'Local links, phase gates and tool syntax', check_documents),
    ]:
        try:
            errors = function()
        except Exception as error:
            errors = [f'{type(error).__name__}: {error}']
        checks.append({'test_id': identifier, 'name': name, 'status': 'FAIL' if errors else 'PASS', 'errors': errors})
    try:
        probes = negative_probes()
        probe_errors = [name for name, passed in probes if not passed]
    except Exception as error:
        probes = []
        probe_errors = [f'{type(error).__name__}: {error}']
    checks.append({'test_id': 'T00-003', 'name': 'In-memory negative configuration probes',
                   'status': 'FAIL' if probe_errors else 'PASS', 'errors': probe_errors,
                   'probes': [{'name': name, 'status': 'PASS' if passed else 'FAIL'} for name, passed in probes]})
    files = project_files()
    hashes = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in files if p.relative_to(ROOT).as_posix() not in OUTPUTS}
    return {'schema_version': 1, 'as_of_client_date': '2026-11-26', 'client_timezone': 'Asia/Calcutta',
            'evidence_class': 'DOCUMENT', 'result': 'PASS' if all(c['status'] == 'PASS' for c in checks) else 'FAIL',
            'checks': checks, 'counts': {'requirements': 43, 'test_definitions': 44, 'decision_records': 27,
            'open_decisions': 23, 'ros_reservations': 15, 'vision_reservations': 10, 'configuration_templates': 5,
            'negative_probes': len(probes), 'source_files_hashed': len(hashes)},
            'external_review_required': ['T00-005 Git outcome', 'T00-006 scope/provenance and stop review'],
            'runtime_and_physical_tests': 'NOT RUN', 'source_sha256': hashes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', help='New JSON path within this workspace; existing files are never overwritten')
    args = parser.parse_args()
    target = None
    if args.report:
        requested = Path(args.report)
        target = (requested if requested.is_absolute() else ROOT / requested).resolve()
        if not target.is_relative_to(ROOT) or target.exists() or not target.parent.is_dir():
            parser.error('report must be a new file in an existing workspace directory')
    result = audit()
    if target:
        with target.open('x', encoding='utf-8', newline='\n') as handle:
            json.dump(result, handle, indent=2)
            handle.write('\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'source_sha256'}, indent=2))
    return 0 if result['result'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
