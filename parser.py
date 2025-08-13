import re

def parse_instance(file_path):
    """
    Lê um arquivo de instância no formato especificado e retorna um dicionário
    com os dados estruturados.
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    data = {
        'stop_coords': {},
        'employee_coords': {},
        'all_employees_to_route': []
    }

    # Extrair parâmetros da primeira linha
    header = lines[0]
    data['num_stops'] = int(re.search(r'(\d+)\s+stops', header).group(1))
    data['num_old_employees'] = int(re.search(r'(\d+)\s+old_students', header).group(1))
    data['num_new_employees'] = int(re.search(r'(\d+)\s+new_students', header).group(1))
    data['capacity'] = int(re.search(r'(\d+)\s+capacity', header).group(1))
    
    num_total_employees = data['num_old_employees'] + data['num_new_employees']

    # Ponteiros para controlar a leitura das seções
    current_line_idx = 1
    
    # Ler coordenadas das paradas (incluindo depósito)
    # A parada 1 (depósito) é tratada com o ID 0 internamente
    for i in range(data['num_stops']):
        line = lines[current_line_idx + i].strip()
        parts = line.split()
        stop_id = int(parts[0])
        x, y = float(parts[1]), float(parts[2])
        if stop_id == 1:
            data['depot_coord'] = (x, y)
        else:
            data['stop_coords'][stop_id] = (x, y)

    current_line_idx += data['num_stops']

    # Ler coordenadas dos colaboradores
    for i in range(num_total_employees):
        line = lines[current_line_idx + i].strip()
        parts = line.split()
        emp_id = int(parts[0])
        x, y = float(parts[1]), float(parts[2])
        data['employee_coords'][emp_id] = (x, y)
    
    current_line_idx += num_total_employees

    # Ler listas de IDs de colaboradores
    old_employees = []
    new_employees = []
    for line in lines[current_line_idx:]:
        line = line.strip()
        if line.startswith("Old Students:"):
            old_employees = [int(x) for x in line.split(':')[1].strip().split()]
        elif line.startswith("New Students:"):
            new_employees = [int(x) for x in line.split(':')[1].strip().split()]

    data['all_employees_to_route'] = old_employees + new_employees
    
    # No problema do artigo, os colaboradores são efetivamente as "paradas" a serem visitadas.
    # Adicionamos as coordenadas dos colaboradores ao dicionário de paradas para unificar os dados.
    data['stop_coords'].update(data['employee_coords'])

    return data