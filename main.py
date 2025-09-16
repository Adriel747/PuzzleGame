# Descripción:
# Este archivo es el punto de entrada para el agente del N-Puzzle (15-puzzle).
# Permite:
#   - Ejecutar experimentos comparando heurísticas y algoritmos de búsqueda.
#   - Resolver un tablero aleatorio y mostrar la solución en consola.
#   - Visualizar la animación del puzzle resuelto paso a paso con pygame.


import argparse
import time
import pygame
from agentePuzzle import generate_random_solvable, HEURISTICS, GOAL, N
from agente import a_star, greedy_best_first
# --- Configuración pygame ---
TILE_SIZE = 100
MARGIN = 5
WIDTH = N * TILE_SIZE
HEIGHT = N * TILE_SIZE
FONT_SIZE = 40


def pretty_print(state):
    for r in range(N):
        row = []
        for v in state[r*N:(r+1)*N]:
            row.append('O' if v == 0 else str(v))
        print(' '.join(row))

def draw_board(screen, state, font):
    screen.fill((30, 30, 30))  # fondo gris oscuro
    for r in range(N):
        for c in range(N):
            value = state[r * N + c]
            rect = pygame.Rect(
                c * TILE_SIZE + MARGIN,
                r * TILE_SIZE + MARGIN,
                TILE_SIZE - MARGIN * 2,
                TILE_SIZE - MARGIN * 2,
            )
            if value != 0:  # dibujar ficha
                pygame.draw.rect(screen, (70, 130, 180), rect)  # azul
                text = font.render(str(value), True, (255, 255, 255))
                text_rect = text.get_rect(center=rect.center)
                screen.blit(text, text_rect)
            else:  # casilla vacía
                pygame.draw.rect(screen, (50, 50, 50), rect)  # gris oscuro
    pygame.display.flip()


def run_experiment(num_instances: int = 10, algorithm: str = 'astar', heuristic_name: str = 'manhattan'):
    alg = a_star if algorithm == 'astar' else greedy_best_first
    h_fn = HEURISTICS[heuristic_name]

    solved = 0
    steps_list = []
    times = []

    for i in range(num_instances):
        s = generate_random_solvable(shuffles=80)
        start_time = time.time()
        sol = alg(s, h_fn)
        elapsed = time.time() - start_time
        if sol is not None:
            solved += 1
            steps_list.append(len(sol))
            times.append(elapsed)
        else:
            steps_list.append(None)
            times.append(elapsed)

        if (i+1) % max(1, num_instances//5) == 0:
            print(f"{i+1}/{num_instances} done; solved so far: {solved}")

    successful_steps = [s for s in steps_list if s is not None]
    avg_steps = sum(successful_steps)/len(successful_steps) if successful_steps else None
    avg_time = sum(times)/len(times) if times else None

    return {
        'instances': num_instances,
        'solved': solved,
        'avg_steps': avg_steps,
        'avg_time': avg_time
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='N-Puzzle agent runner.')
    parser.add_argument('--experiment', action='store_true')
    parser.add_argument('--instances', type=int, default=5)
    parser.add_argument('--algorithm', choices=['astar', 'greedy'], default='astar')
    parser.add_argument('--heuristic', choices=list(HEURISTICS.keys()), default='manhattan')
    args = parser.parse_args()

    if args.experiment:
        print('Running experiment...')
        res = run_experiment(num_instances=args.instances, algorithm=args.algorithm, heuristic_name=args.heuristic)
        print(res)
    else:
        start = generate_random_solvable(shuffles=40)
        print('Start state:')
        pretty_print(start)

        print('\nSolving with', args.algorithm, args.heuristic)
        alg = a_star if args.algorithm == 'astar' else greedy_best_first
        t0 = time.time()
        sol = alg(start, HEURISTICS[args.heuristic])
        t1 = time.time()

        if sol is None:
            print('No solution found.')
        else:
            print('Solution length:', len(sol))
            print('Time:', t1-t0)
            print('Moves:', sol)

            print('\nFinal state (goal):')
            pretty_print(GOAL)

            # --- Mostrar en pygame ---
            pygame.init()
            screen = pygame.display.set_mode((WIDTH, HEIGHT))
            pygame.display.set_caption("N-Puzzle")
            font = pygame.font.SysFont(None, FONT_SIZE)

            state = start
            running = True
            step = 0
            draw_board(screen, state, font)

            while running:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        running = False

                if sol and step < len(sol):
                    move = sol[step]
                    from agentePuzzle import successors
                    for succ, act in successors(state):
                        if act == move:
                            state = succ
                            break
                    draw_board(screen, state, font)
                    step += 1
                    pygame.time.delay(500)  # 500 ms entre movimientos
