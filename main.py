import sys
import os
import random
from parser import parse_instance
# Importa TODAS as funções necessárias de heuristics.py
from heuristics import (
    calculate_solution_distance,
    cheapest_insertion, 
    apply_two_opt_to_solution, 
    simulated_annealing
)


def print_solution_summary(title, solution_data, all_coords):
    """Imprime um resumo conciso da solução e retorna a distância."""
    print(f"{title:<32}", end="")
    if not solution_data or not solution_data.get('routes'):
        print("Nenhuma solução válida foi gerada.")
        return 0
    
    total_distance = calculate_solution_distance(solution_data, all_coords)
    num_routes = len(solution_data['routes'])
    print(f"Solução: {num_routes} rotas, Distância Total: {total_distance:.2f}")
    return total_distance

def run_solver_for_instance(instance_path):
    """Executa todo o processo de resolução para um único arquivo de instância."""
    print("=" * 70)
    print(f"Processando Instância: {os.path.basename(instance_path)}")
    print("=" * 70)

    try:
        data = parse_instance(instance_path)
    except Exception as e:
        print(f"Ocorreu um erro ao processar o arquivo: {e}\n")
        return

    all_employees = data['all_employees_to_route']
    num_to_select = int(len(all_employees) * 0.9)
    selected_employees = random.sample(all_employees, num_to_select)
    data['all_employees_to_route'] = selected_employees
    print(f"Adaptação para Cenário 1: Selecionados aleatoriamente {len(selected_employees)} de {len(all_employees)} colaboradores (90%).\n")
    
    all_coords = {0: data['depot_coord']}
    all_coords.update(data['stop_coords'])

    # ETAPA 1: Heurística Construtiva
    initial_solution = cheapest_insertion(data, all_coords)
    print_solution_summary("Resultado (Inserção Mais Barata):", initial_solution, all_coords)

    # ETAPA 2: Busca Local (2-Opt)
    local_search_solution = apply_two_opt_to_solution(initial_solution, all_coords)
    local_search_distance = print_solution_summary("Resultado (2-Opt Otimizado):", local_search_solution, all_coords)

    # ETAPA 3: Meta-heurística (Simulated Annealing)
    initial_temp = 1000
    final_temp = 1
    cooling_rate = 0.995

    sa_solution = simulated_annealing(local_search_solution, all_coords, initial_temp, final_temp, cooling_rate)
    sa_distance = print_solution_summary("Resultado (Simulated Annealing):", sa_solution, all_coords)

    if local_search_distance > 0 and sa_distance < local_search_distance:
        improvement = sa_distance - local_search_distance
        improvement_percent = (improvement / local_search_distance) * 100
        print(f"\nMelhoria do SA sobre o 2-Opt: {improvement:.2f} (Redução de {-improvement_percent:.2f}%)")
    
    print("-" * 70 + "\n")


def main():
    """Ponto de entrada principal do script."""
    if len(sys.argv) < 2:
        print("Uso:\n  Para um único arquivo: python main.py caminho/para/instancia.txt\n  Para um diretório:     python main.py caminho/para/diretorio/")
        sys.exit(1)

    input_path = sys.argv[1]
    if not os.path.exists(input_path):
        print(f"Erro: O caminho '{input_path}' não foi encontrado.")
        sys.exit(1)

    if os.path.isdir(input_path):
        print(f"Iniciando execução para o Cenário 1 em todas as instâncias de: '{input_path}'\n")
        instance_files = [f for f in sorted(os.listdir(input_path)) if f.endswith('.txt')]
        if not instance_files:
            print("Nenhum arquivo .txt encontrado no diretório.")
            return
        
        for filename in instance_files:
            full_path = os.path.join(input_path, filename)
            run_solver_for_instance(full_path)
    else:
        run_solver_for_instance(input_path)


if __name__ == "__main__":
    main()