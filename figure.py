# =================================================================
# === Project 4: University Prerequisite Checker (FINAL PRESENTATION) ===
# =================================================================

import networkx as nx
import matplotlib.pyplot as plt
import collections
from typing import Dict, List, Set, Tuple, Any, Optional

# --- 1. HELPER FUNCTIONS ---

def get_course_mapping(graph_dict: Dict[str, List[str]]) -> Tuple[Dict[str, int], Dict[int, str]]:
    all_courses_set = set(graph_dict.keys())
    for prereq_list in graph_dict.values():
        all_courses_set.update(prereq_list)
    sorted_courses = sorted(list(all_courses_set))
    course_to_id = {course: i for i, course in enumerate(sorted_courses)}
    id_to_course = {i: course for i, course in enumerate(sorted_courses)}
    return course_to_id, id_to_course

# --- 2. ALGORITHM: CYCLE DETECTION ---

def detect_cycle(graph: Dict[str, List[str]], all_courses: Set[str]) -> Tuple[bool, Optional[List[str]]]:
    visited = set()
    visiting = set()
    parent_map = {} 

    def dfs(course: str) -> Tuple[bool, Optional[List[str]]]:
        visited.add(course)
        visiting.add(course)

        if course in graph:
            for prereq in graph[course]:
                parent_map[prereq] = course
                if prereq not in visited:
                    cycle_found_recursive, path_recursive = dfs(prereq)
                    if cycle_found_recursive: return True, path_recursive
                elif prereq in visiting:
                    # Reconstruct path
                    cycle_path = []
                    current = course
                    while current != prereq:
                        cycle_path.append(current)
                        current = parent_map.get(current)
                        if current is None or current in cycle_path: break 
                    cycle_path.append(prereq)
                    cycle_path.reverse()
                    cycle_path.append(prereq)
                    return True, cycle_path
        
        visiting.remove(course)
        return False, None

    for course_name in all_courses:
        if course_name not in visited:
            cycle_found, path = dfs(course_name)
            if cycle_found: return True, path
    return False, None

# --- 3. ALGORITHM: VALID ORDER ---

def find_valid_order(graph: Dict[str, List[str]], all_courses: Set[str], course_to_id: Dict[str, int]) -> None:
    stack = []
    visited = set()

    def dfs_sort(course: str):
        visited.add(course)
        if course in graph:
            for prereq in graph[course]:
                if prereq not in visited: dfs_sort(prereq)
        stack.append(course)

    for course_name in all_courses:
        if course_name not in visited: dfs_sort(course_name)
    
    print("\n--- ✅ Recommended Study Plan (Valid Order) ---")
    count = 1
    for i in range(len(stack) - 1, -1, -1):
        print(f"  Step {count}: {stack[i]}")
        count += 1
    print("-" * 40)

# --- 4. ALGORITHM: SINGLE COURSE PREREQ ---

def find_all_prerequisites_for_course(graph: Dict[str, List[str]], target_course: str) -> Set[str]:
    all_prereqs = set()
    def dfs_prereq(course: str):
        if course in graph:
            for prereq in graph[course]:
                if prereq not in all_prereqs:
                    all_prereqs.add(prereq)
                    dfs_prereq(prereq)
    
    # Check if course exists
    all_known = set(graph.keys())
    for v in graph.values(): all_known.update(v)
    
    if target_course not in all_known: return None
    dfs_prereq(target_course)
    return all_prereqs

# --- 5. VISUALIZATION (UPDATED TO FIX OVERLAPPING) ---

def visualize_graph(graph_dict: Dict[str, List[str]], course_to_id: Dict[str, int], 
                    title: str = "", is_cycle: bool = False, cycle_path: List[str] = None) -> None:
    G = nx.DiGraph()
    node_labels = {}

    for course_name, course_id in course_to_id.items():
        node_labels[course_name] = f"{course_name}\n({course_id})"
        G.add_node(course_name)

    for course, prereqs in graph_dict.items():
        for prereq in prereqs:
            G.add_edge(prereq, course)

    # Styling
    if is_cycle and cycle_path:
        # Create edge set for cycle
        cycle_edges = set()
        for i in range(len(cycle_path)-1):
            cycle_edges.add((cycle_path[i], cycle_path[i+1]))
            
        node_colors = ['#FF5733' if node in cycle_path else '#E0E0E0' for node in G.nodes()]
        node_sizes = [6000 if node in cycle_path else 2000 for node in G.nodes()]
        edge_colors = ['#FF5733' if edge in cycle_edges else '#D3D3D3' for edge in G.edges()]
        edge_widths = [3.0 if edge in cycle_edges else 1.0 for edge in G.edges()]
    else:
        node_colors = '#90EE90'
        node_sizes = 2500
        edge_colors = '#808080'
        edge_widths = 1.0

    plt.figure(figsize=(14, 9)) # Bigger window
    
    # === FIX: Increased k value to 2.5 to spread nodes apart ===
    pos = nx.spring_layout(G, k=2.5, iterations=100, seed=42)
    
    nx.draw(G, pos, labels=node_labels, node_color=node_colors, node_size=node_sizes,
            font_size=9, font_weight='bold', arrowsize=20, edge_color=edge_colors,
            width=edge_widths, alpha=0.9)
    
    plt.title(title, size=16, weight='bold')
    plt.show()

# =================================================================
# === MAIN PROGRAM EXECUTION ===
# =================================================================

if __name__ == "__main__":
    
    # 1. THE IMPOSSIBLE SCENARIO (Complex Cycles)
    cycle_graph = {
        'Final Year Project': ['AI'],
        'AI': ['DSA', 'Stats'],
        
        # Coding Loop (Red)
        'DSA': ['OOP'],
        'OOP': ['Programming Fund.'],
        'Programming Fund.': ['DSA'], # Error here
        
        # Math Loop (Red)
        'Stats': ['Linear Algebra'],
        'Linear Algebra': ['Calculus'],
        'Calculus': ['Stats']         # Error here
    }

    # 2. THE VALID SOLUTION (Fixed)
    valid_solution_graph = {
        'Final Year Project': ['AI'],
        'AI': ['DSA', 'Stats'],
        'DSA': ['OOP'],
        'OOP': ['Programming Fund.'],
        'Programming Fund.': [],
        'Stats': ['Linear Algebra'],
        'Linear Algebra': ['Calculus'],
        'Calculus': []
    }

    while True:
        print("\n" + "="*55)
        print(" UNIVERSITY PREREQUISITE CHECKER SYSTEM ")
        print("="*55)
        print("1. Test 'Complex Cycles' (Coding Loop + Math Loop)")
        print("2. Test 'Valid Roadmap' (Solution)")
        print("3. Check Prerequisites for a Specific Course")
        print("4. Exit Program")
        
        choice = input("\nEnter choice: ")

        if choice == '1':
            print("\n>>> Loading Scenario 1: Impossible Curriculum...")
            g_data = cycle_graph
            c_map, _ = get_course_mapping(g_data)
            
            found, path = detect_cycle(g_data, set(c_map.keys()))
            
            if found:
                print(f"CRITICAL ERROR: Cycle Detected!")
                print(f"Loop path: {' -> '.join(path)}")
                visualize_graph(g_data, c_map, "ERROR: Complex Cycles Detected", True, path)
            else:
                print("No cycle found.")

        elif choice == '2':
            print("\n>>> Loading Scenario 2: Valid Solution...")
            g_data = valid_solution_graph
            c_map, _ = get_course_mapping(g_data)
            
            found, path = detect_cycle(g_data, set(c_map.keys()))
            
            if not found:
                print("✅ System Status: OK")
                visualize_graph(g_data, c_map, "Valid Roadmap (Solved)", False)
                find_valid_order(g_data, set(c_map.keys()), c_map)
            else:
                print("Cycle found!")

        elif choice == '3':
            target = input("\nEnter Course Name: ").strip()
            g_data = valid_solution_graph # Check against valid graph
            reqs = find_all_prerequisites_for_course(g_data, target)
            
            if reqs is not None:
                if reqs:
                    print(f"\n Needs: {', '.join(reqs)}")
                else:
                    print(f"\n No prerequisites.")
            else:
                print("❌ Course not found.")

        elif choice == '4':
            break