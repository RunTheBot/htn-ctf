#!/usr/bin/env python3
"""
Maze BFS Solver
Solves a maze using Breadth-First Search where:
- '#' represents walls
- 'S' is the start position
- 'E' is the end position
- All other characters form a key when traversed in the correct path
"""

from collections import deque
import sys

def read_maze(filename):
    """Read the maze from a text file."""
    with open(filename, 'r', encoding='utf-8') as f:
        return [list(line.rstrip('\n')) for line in f]

def find_start_end(maze):
    """Find the start (S) and end (E) positions in the maze."""
    start = None
    end = None
    
    for i, row in enumerate(maze):
        for j, cell in enumerate(row):
            if cell == 'S':
                start = (i, j)
            elif cell == 'E':
                end = (i, j)
    
    return start, end

def is_valid_position(maze, row, col):
    """Check if a position is valid (within bounds and not a wall)."""
    return (0 <= row < len(maze) and 
            0 <= col < len(maze[0]) and 
            maze[row][col] != '#')

def bfs_solve_maze(maze):
    """
    Solve the maze using BFS and return the path and collected key.
    Returns: (path, key) where path is list of coordinates and key is the collected string
    """
    start, end = find_start_end(maze)
    
    if not start or not end:
        raise ValueError("Could not find start (S) or end (E) in the maze")
    
    # BFS setup
    queue = deque([(start, [start])])  # (current_position, path)
    visited = set([start])
    
    # Directions: up, down, left, right
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    
    while queue:
        (current_row, current_col), path = queue.popleft()
        
        # Check if we reached the end
        if (current_row, current_col) == end:
            # Construct the key from the path
            key = ""
            for row, col in path:
                cell = maze[row][col]
                if cell not in ['S', 'E', '#']:  # Collect all non-wall, non-start/end characters
                    key += cell
            
            return path, key
        
        # Explore all valid neighboring positions
        for dr, dc in directions:
            new_row, new_col = current_row + dr, current_col + dc
            new_pos = (new_row, new_col)
            
            if (is_valid_position(maze, new_row, new_col) and 
                new_pos not in visited):
                
                visited.add(new_pos)
                new_path = path + [new_pos]
                queue.append((new_pos, new_path))
    
    return None, None  # No solution found

def print_solution(maze, path):
    """Print the maze with the solution path marked."""
    if not path:
        print("No solution found!")
        return
    
    # Create a copy of the maze for visualization
    solution_maze = [row[:] for row in maze]
    
    # Mark the path (except start and end)
    for i, (row, col) in enumerate(path):
        if solution_maze[row][col] not in ['S', 'E']:
            solution_maze[row][col] = '*'
    
    # Print the solution
    print("Solution path:")
    for row in solution_maze:
        print(''.join(row))

def main():
    """Main function to solve the maze."""
    maze_file = "maze_hidden_morse.txt"
    
    try:
        # Read the maze
        print(f"Reading maze from {maze_file}...")
        maze = read_maze(maze_file)
        print(f"Maze size: {len(maze)} x {len(maze[0]) if maze else 0}")
        
        # Solve the maze
        print("Solving maze using BFS...")
        path, key = bfs_solve_maze(maze)
        
        if path:
            print(f"✅ Solution found!")
            print(f"Path length: {len(path)} steps")
            print(f"🔑 Collected key: '{key}'")
            print(f"🔑 Key length: {len(key)} characters")
            
            # Print first few and last few steps
            print(f"\nFirst 5 steps: {path[:5]}")
            print(f"Last 5 steps: {path[-5:]}")
            
            # Ask user if they want to see the full solution visualization
            response = input("\nShow full solution visualization? (y/n): ").lower().strip()
            if response == 'y':
                print_solution(maze, path)
            
            # Save the key to a file
            with open("extracted_key.txt", "w", encoding='utf-8') as f:
                f.write(key)
            print(f"\n💾 Key saved to 'extracted_key.txt'")
            
        else:
            print("❌ No solution found!")
            
    except FileNotFoundError:
        print(f"Error: Could not find maze file '{maze_file}'")
        print("Make sure the file exists in the current directory.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
