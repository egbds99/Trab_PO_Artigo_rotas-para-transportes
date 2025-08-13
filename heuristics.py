import math
import random

# ==============================================================================
# FUNÇÕES DE CÁLCULO
# ==============================================================================

def calculate_distance(p1, p2):
    """Calcula a distância euclidiana entre dois pontos."""
    return math.dist(p1, p2)

def calculate_solution_distance(solution, all_coords):
    """Calcula a distância total de uma solução (conjunto de rotas)."""
    if not solution or not solution.get('routes'):
        return 0
    
    total_distance = 0
    for route in solution['routes']:
        for i in range(len(route) - 1):
            p1_id = route[i]
            p2_id = route[i+1]
            total_distance += calculate_distance(all_coords[p1_id], all_coords[p2_id])
    return total_distance

# ==============================================================================
# HEURÍSTICA CONSTRUTIVA
# ==============================================================================

def cheapest_insertion(data, all_coords):
    """Heurística construtiva de Inserção Mais Barata para o PRV."""
    capacity = data['capacity']
    unrouted_employees = list(data['all_employees_to_route'])
    
    routes = [[0, 0]]
    loads = [0]
    
    while unrouted_employees:
        best_insertion = {'cost': float('inf'), 'employee_id': None, 'route_idx': None, 'pos': None}

        for employee_id in unrouted_employees:
            for i, route in enumerate(routes):
                if loads[i] >= capacity:
                    continue

                for j in range(len(route) - 1):
                    p_before_id, p_after_id = route[j], route[j+1]
                    
                    cost = (calculate_distance(all_coords[p_before_id], all_coords[employee_id]) +
                            calculate_distance(all_coords[employee_id], all_coords[p_after_id]) -
                            calculate_distance(all_coords[p_before_id], all_coords[p_after_id]))

                    if cost < best_insertion['cost']:
                        best_insertion.update(cost=cost, employee_id=employee_id, route_idx=i, pos=j + 1)
        
        if best_insertion['employee_id'] is not None:
            emp_id, route_idx, pos = best_insertion['employee_id'], best_insertion['route_idx'], best_insertion['pos']
            routes[route_idx].insert(pos, emp_id)
            loads[route_idx] += 1
            unrouted_employees.remove(emp_id)
        else:
            if not unrouted_employees: break
            routes.append([0, 0])
            loads.append(0)
            
    return {'routes': routes, 'loads': loads}

# ==============================================================================
# BUSCA LOCAL
# ==============================================================================

def two_opt(route, all_coords):
    """Otimização de busca local 2-Opt para uma única rota."""
    best_route = route
    improved = True
    while improved:
        improved = False
        for i in range(1, len(best_route) - 2):
            for j in range(i + 1, len(best_route)):
                if j == i + 1: continue
                
                p_a_id, p_b_id = best_route[i-1], best_route[i]
                p_c_id, p_d_id = best_route[j-1], best_route[j]

                original_dist = calculate_distance(all_coords[p_a_id], all_coords[p_b_id]) + calculate_distance(all_coords[p_c_id], all_coords[p_d_id])
                new_dist = calculate_distance(all_coords[p_a_id], all_coords[p_c_id]) + calculate_distance(all_coords[p_b_id], all_coords[p_d_id])

                if new_dist < original_dist:
                    best_route[i:j] = best_route[i:j][::-1]
                    improved = True
                    break
            if improved:
                break
    return best_route

def apply_two_opt_to_solution(solution, all_coords):
    """Aplica a otimização 2-Opt em cada rota de uma solução."""
    if not solution: return None
    optimized_routes = [two_opt(r, all_coords) if len(r) > 3 else r for r in solution['routes']]
    return {'routes': optimized_routes, 'loads': solution['loads']}

# ==============================================================================
# META-HEURÍSTICA
# ==============================================================================

def simulated_annealing(solution, all_coords, initial_temp, final_temp, cooling_rate):
    """Otimização com a meta-heurística Simulated Annealing."""
    if not solution: return None

    current_solution_routes = [r[:] for r in solution['routes']]
    best_solution_routes = [r[:] for r in current_solution_routes]
    
    current_cost = calculate_solution_distance({'routes': current_solution_routes}, all_coords)
    best_cost = current_cost
    
    temp = initial_temp

    while temp > final_temp:
        neighbor_solution_routes = [r[:] for r in current_solution_routes]
        
        routable_routes_indices = [i for i, r in enumerate(neighbor_solution_routes) if len(r) > 3]
        if not routable_routes_indices: break

        route_idx_to_change = random.choice(routable_routes_indices)
        route_to_change = neighbor_solution_routes[route_idx_to_change]
        
        i, j = random.sample(range(1, len(route_to_change) -1), 2)
        if i > j: i, j = j, i
        
        route_to_change[i:j+1] = route_to_change[i:j+1][::-1]
        
        neighbor_cost = calculate_solution_distance({'routes': neighbor_solution_routes}, all_coords)
        cost_delta = neighbor_cost - current_cost

        if cost_delta < 0 or (cost_delta > 0 and math.exp(-cost_delta / temp) > random.random()):
            current_solution_routes = neighbor_solution_routes
            current_cost = neighbor_cost

            if current_cost < best_cost:
                best_solution_routes = current_solution_routes
                best_cost = current_cost
        
        temp *= cooling_rate

    return {'routes': best_solution_routes, 'loads': solution['loads']}