# Purpose: Build a simple text-based adventure game for the Python refresher course project.

print("Adventure game setup is working!")

try:
    input_func = raw_input
except NameError:
    input_func = input


def start_game():
    """Introduce the game and ask for the player's name."""
    print("\n=== The Lost Treasure Adventure ===")
    print("A mysterious treasure lies hidden in an ancient land.")
    name = input_func("What is your name, explorer? ").strip()
    if not name:
        name = "Adventurer"
    print("Welcome, {0}! Your journey begins now.".format(name))
    print("You stand at a crossroad. Two paths lie ahead:")
    print("1. Enter the dark forest")
    print("2. Enter the mysterious cave")
    choice = input_func("Choose your path (forest/cave): ").strip().lower()
    if choice == "forest":
        forest_path()
    elif choice == "cave":
        cave_path()
    else:
        print("That choice is not recognized. The path closes behind you.")
        print("You lose the adventure.")


def forest_path():
    """Handle the forest path choices."""
    print("\nYou walk into a dense forest. The trees whisper around you.")
    print("A river flows nearby, and a tall tree stands over the clearing.")
    choice = input_func("Do you follow the river or climb the tree? (river/tree): ").strip().lower()
    if choice == "river":
        print("The river leads you to a hidden stone bridge.")
        print("You find a clue pointing toward the treasure.")
        print("You are one step closer to victory!")
    elif choice == "tree":
        print("From the tree, you spot the treasure chamber shining below.")
        print("You win the adventure and claim the treasure!")
    else:
        print("Your indecision causes you to lose your way.")
        print("The quest ends in failure.")


def cave_path():
    """Handle the cave path choices."""
    print("\nYou enter a mysterious cave. The air is cold and damp.")
    print("A torch lies on the ground, and a dark tunnel stretches deeper.")
    choice = input_func("Do you light the torch or proceed in the dark? (torch/dark): ").strip().lower()
    if choice == "torch":
        print("The torch reveals ancient carvings and a hidden passage.")
        print("You discover the treasure chamber!")
        print("You win the adventure!")
    elif choice == "dark":
        print("The darkness hides a dangerous pit.")
        print("You fall and lose the adventure.")
    else:
        print("Your choice is unclear, and the cave traps you.")
        print("The quest ends in failure.")


def play_again():
    """Ask the user whether they want to restart the game."""
    answer = input_func("Would you like to play again? (yes/no): ").strip().lower()
    return answer == "yes"


if __name__ == "__main__":
    while True:
        start_game()
        if not play_again():
            print("Thanks for playing the adventure game!")
            break
