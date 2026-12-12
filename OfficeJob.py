import random

# Display available choices logic - Jose
    
class Player():
    """
    Manages the player's points and choice history throughout the game.
    """ 
    # Moved the the functionality of updating points and history to a class
    # based system that creates an object of the Player
    def __init__(self, points = 0, history = None):
        """
        Initialize the player's points and choice history.

        Primary author: Jose Ramirez
        Techniques claimed: None
        """
        self.points = points
        self.history = history if history is not None else []
        
    def update_points(self, adder):
        """
        Increase or decrease the player's current points.

        Primary author: Jose Ramirez
        Techniques claimed: None
        """
        self.points = self.points + adder
        
    def update_history(self, choice):
        """
        Add the player's selected choice to their history.

        Primary author: Jose Ramirez
        Techniques claimed: None
        """
        self.history.append(choice)
    
    def reset(self):
        """
        Reset the player's points and clear their choice history.

        Primary author: Jose Ramirez
        Techniques claimed: None
        """
        self.points = 0
        self.history = []
        
# Display available choices logic - Jose Ramirez
def available_choices(choices, points, history=None):
    """
    Determine which choices are available to the player based on
    their points, previous choices, and choice restrictions.

    Args:
        choices (dict): All choices and their requirements.
        points (int): The player's current points.
        history (list, optional): The player's previous choices.

    Returns:
        dict: Choices that the player is currently allowed to make.

    Raises:
        ValueError: If the player's points are negative.

    Primary author: Jose Ramirez
    Techniques claimed: Conditional expressions
    """
    if history is None:
        history = []
    if points < 0:
        raise ValueError("Points cannot be negative")

    available = {}

    for choice in choices:
        # Each choice is (required_history, min_points) or
        # (required_history, min_points, blocked_by)
        required_history, min_points = choices[choice][:2]
        blocked_by = choices[choice][2] if len(choices[choice]) > 2 else []

        if choice in history:
            continue  # already picked, so it goes away

        if points >= min_points:
            allowed = True

            for past_choice in required_history:
                if past_choice not in history:
                    allowed = False

            for past_choice in blocked_by:
                if past_choice in history:
                    allowed = False

            if allowed:
                available[choice] = choices[choice]

    return available

def validate_story(choices, choices_results, endings):
    """
    Validate story choices, requirements, results, and endings.

    Args:
        choices (dict): All story choices and requirements.
        choices_results (dict): Results of each choice.
        endings (dict): Choices that end the game.

    Returns:
        list: Errors found in the story data.

    Primary author: Jose Ramirez
    Techniques claimed: Set operations (difference)
    """
    errors = []

    # Check for missing results
    missing_results = set(choices) - set(choices_results)

    for choice in missing_results:
        errors.append(f"Missing result for: {choice}")

    # Check choice requirements
    for choice in choices:
        required_history = choices[choice][0]
        min_points = choices[choice][1]

        if min_points < 0:
            errors.append(f"Invalid minimum points for: {choice}")

        for required_choice in required_history:
            if required_choice not in choices:
                errors.append(f"Missing required choice: {required_choice}")

            if required_choice == choice:
                errors.append(f"{choice} cannot require itself")

        # Check blocked choices
        if len(choices[choice]) > 2:
            blocked_by = choices[choice][2]

            for blocked_choice in blocked_by:
                if blocked_choice not in choices:
                    errors.append(f"Invalid blocked choice: {blocked_choice}")

                if blocked_choice in required_history:
                    errors.append(f"{choice} requires and blocks {blocked_choice}")

    # Check for results without matching choices
    invalid_results = set(choices_results) - set(choices)

    for choice in invalid_results:
        errors.append(f"Result has no matching choice: {choice}")

    # Check for invalid endings
    invalid_endings = set(endings) - set(choices)

    for ending in invalid_endings:
        errors.append(f"Invalid ending: {ending}")

    return errors

# Apply player choice logic - Jacob
def apply_choice(player1, choice, choices, choices_results):
    """
    Apply the players choice by determining the actual effect of the choice, 
    then add choice to history. If the player points hit 0 or below they
    reset.

    Args:
        player1 (Player): The player making the choice
        choice (str): The name of the choice they picked
        choices (dict): All story choices and requirements
        choices_results (dict): The effects of all choices

    Returns:
        bool: True or false based on if player survives or dies

    Raises:
        ValueError: If the player points are negative or the choice
        is not valid
        
    Side effects:
        Changes player points and effects are applied. choice is added to players 
        history. If they die player is reset. Minigame effects are determined also.
        
    Primary author: Jacob Francis
    Techniques claimed: Sequence unpacking
    """

    if player1.points < 0:
        raise ValueError("Points cannot be negative")

    if choice not in choices or choice not in available_choices(choices, player1.points, player1.history):
        raise ValueError("This is not a valid choice")

    for type, adder in choices_results[choice]:
        if type == "points":
            player1.update_points(adder)
        elif type == "minigame":
            if adder == "rps":
                player1.update_points(run_rps_minigame())
            else:
                player1.update_points(run_minigame(adder, lives=4, max_number=4))
        if player1.points <= 0:
            player1.reset()
            return False

    player1.update_history(choice)
    return (True)

# Correct choice logic function - Josh
def correct_choice(choice, history, correct_choice):
    """
    Checks whether the player's choice is correct based on the next step of its current 
    path so far. Everything from the player's choices would have to match for the new choice
    to be taken into account. 

    Args: 
        choice (str): the current choice the player is about to make
        history (list): the choices the player has made in the past 
        correct_choice (list): the list of correct choices in order 

    Returns: 
        bool: True if the history and the current choice match with the list of correct choices.
        Otherwise, returns false if the player has a mismatch in their past story choices or if the 
        player finish the story. 

    Raises: 
        ValueError: if correct_choice doesnt exist 
    """
    
    if not correct_choice:
        raise ValueError("correct_path cannot be empty")

    if len(history) >= len(correct_choice):
        return False

    for i in range(len(history)):
        if history[i] != correct_choice[i]:
            return False

    return choice == correct_choice[len(history)]

# Minigame logic function - Chandler
def run_minigame(minigame, lives=3, max_number=5):
    """
    Runs a minigame where the player guesses a number from 1 to max_number.
    If the player guesses wrong or enters something that isn't a number, they
    lose a life. The secret number changes every round. The minigame ends when
    the player runs out of lives.

    Args:
        minigame (str): name of the minigame (currently unused)
        lives (int, optional): number of lives the player starts with.
            Defaults to 3.
        max_number (int, optional): highest number the secret number can be.
            Defaults to 5.

    Returns:
        int: number of rounds the player guessed correctly (rounds_survived)

    Raises:
        ValueError: if lives is 0 or less

    Primary author: Chandler
    Techniques claimed: Optional parameters and keyword arguments
    """
    if lives <= 0:
        raise ValueError("lives must be positive")

    rounds_survived = 0

    while lives > 0:
        secret = random.randint(1, max_number)
        print(f"\nRound {rounds_survived + 1} | Lives: {lives}")
        guess_text = input(f"Guess a number from 1 to {max_number}: ")

        if not guess_text.isdigit():
            print("That's not a number. You lose a life!")
            lives -= 1
        elif int(guess_text) == secret:
            print("Correct! You survive this round.")
            rounds_survived += 1
        else:
            print(f"Wrong! It was {secret}. You lose a life.")
            lives -= 1

    print(f"\nYou died after surviving {rounds_survived} rounds.")
    return rounds_survived

# Rock paper scissors minigame - Chandler
def run_rps_minigame(rounds_to_win=2):
    """
    Plays rock paper scissors against the manager. The first side to win
    rounds_to_win rounds wins the match (a best-of-3 by default). Ties replay
    the round, and invalid input doesn't cost the player anything.

    After the first round, the manager plays whatever beats the player's
    most-used move so far, so repeating the same move is a losing strategy.
    The manager's first move is random.

    Args:
        rounds_to_win (int, optional): number of round wins needed to win
            the match. Defaults to 2.

    Returns:
        int: 30 points if the player wins the match, otherwise 0

    Side effects:
        Prints the score and each round's result, and reads the player's
        moves from input().

    Primary author: Chandler
    Techniques claimed: Key function (max with key=)
    """
    beats = {"rock": "scissors", "paper": "rock", "scissors": "paper"}
    player_wins = 0
    manager_wins = 0
    player_moves = []
    counters = {"rock": "paper", "paper": "scissors", "scissors": "rock"}
    print("\nMANAGER: Beat me at rock paper scissors and the job is yours.")

    while player_wins < rounds_to_win and manager_wins < rounds_to_win:
        print(f"\nScore - You: {player_wins} | Manager: {manager_wins}")
        player = input("Rock, paper, or scissors? ").strip().lower()

        if player not in beats:
            print("MANAGER: That's not a move. Try again.")
            continue

        if player_moves:
            favorite = max(beats, key=player_moves.count)
            manager = counters[favorite]
        else:
            manager = random.choice(list(beats))
        player_moves.append(player)
        print(f"MANAGER plays {manager}.")

        if player == manager:
            print("Tie! Go again.")
        elif beats[player] == manager:
            print("You win the round!")
            player_wins += 1
        else:
            print("The manager wins the round.")
            manager_wins += 1

    if player_wins > manager_wins:
        print("\nMANAGER: Hmph. Well played.")
        return 30

    print("\nMANAGER: Better luck next time, kid.")
    return 0

# ---------------------------------------------------------------------------
# STORY DATA
# choices:  name -> (required_history, min_points)  or  (..., blocked_by)
# results:  name -> list of (effect type, amount)
# endings:  name -> text shown when that choice ends the game
#
# Story map:
#   Enter the office
#   |- Break room -> Drink the coffee / Press the red button (death!)
#   |              -> Crawl into the hole -> Follow the tunnel
#   |                    -> Take the treasure (ending) / Free the beast (ending)
#   |- Cubicle room -> Chat with coworker
#                   -> Walk out the back door (ending, only if you haven't taken the key)
#                   -> Pick up key -> Open manager's office
#                         -> Accept the promotion (ending) / Quit on the spot (ending)
# ---------------------------------------------------------------------------
choices = {
    "Enter the office": ([], 0),

    # Level 2
    "Go into the break room": (["Enter the office"], 0),
    "Walk into the cubicle room": (["Enter the office"], 5),

    # Break room branch
    "Drink the mystery coffee": (["Go into the break room"], 0),
    "Press the big red button": (["Go into the break room"], 0),
    "Crawl into the hole": (["Go into the break room"], 0, ["Open the manager's office"]),
    "Follow the tunnel to the basement": (["Crawl into the hole"], 0),
    "Take the beast's treasure": (["Follow the tunnel to the basement"], 50),
    "Free the beast": (["Follow the tunnel to the basement"], 0),

    # Cubicle branch
    "Chat with the friendly coworker": (["Walk into the cubicle room"], 0),
    "Walk out the back door": (["Walk into the cubicle room"], 0, ["Pick up key"]),
    "Pick up key": (["Walk into the cubicle room"], 0),
    "Open the manager's office": (["Pick up key"], 15, ["Crawl into the hole"]),
    "Accept the promotion": (["Open the manager's office"], 40),
    "Quit on the spot": (["Open the manager's office"], 0),
}

choices_results = {
    "Enter the office": [("points", 5)],

    "Go into the break room": [("points", 5)],
    "Walk into the cubicle room": [("points", 5)],

    "Drink the mystery coffee": [("points", 10)],
    "Press the big red button": [("points", -1000)],  # instant death
    "Crawl into the hole": [("minigame", "beast"), ("points", 50)],
    "Follow the tunnel to the basement": [("points", 10)],
    "Take the beast's treasure": [("points", 100)],
    "Free the beast": [("points", 75)],

    "Chat with the friendly coworker": [("points", 5)],
    "Walk out the back door": [("points", 5)],
    "Pick up key": [("points", 5)],
    "Open the manager's office": [("minigame", "rps")],
    "Accept the promotion": [("points", 50)],
    "Quit on the spot": [("points", 25)],
}

endings = {
    "Take the beast's treasure": "ENDING: You grab the treasure and vanish. Who needs a 9-to-5 anyway? (Rich Ending)",
    "Free the beast": "ENDING: The beast becomes your coworker... and somehow gets promoted before you. (Weird Ending)",
    "Walk out the back door": "ENDING: You walk out on day one. Your mom is disappointed. (Coward Ending)",
    "Accept the promotion": "ENDING: Promoted on day one! You are now Employee 4053, Regional Manager. (Corporate Ending)",
    "Quit on the spot": "ENDING: You quit and walk out with your head held high. Freedom! (Rebel Ending)",
}

# Game loop logic main method - Jacob
def __main__():
    """
    Main game logic loop that shows the intro, asks for the player name, 
    loops through choices until the player dies, and then reaches an ending.

    Side effects:
        Prints the title, story text, choices, points.  Creates a player class 
        instance and updates it through apply_choice as the game goes. All 
        methods essentially show up in the main method.
        
    Primary author: Jacob Francis
    Techniques claimed: Sequence unpacking 
    """
    errors = validate_story(choices, choices_results, endings)

    if errors:
        print("Story validation failed:")

        for error in errors:
            print(f"- {error}")

        return

    print("Story validation successful.")
    
    game_title = r"""
      ___   __  __ _                 _       _     
     / _ \ / _|/ _(_) ___ ___       | | ___ | |__  
    | | | | |_| |_| |/ __/ _ \   _  | |/ _ \| '_ \ 
    | |_| |  _|  _| | (_|  __/  | |_| | (_) | |_) |
     \___/|_| |_| |_|\___\___|   \___/ \___/|_.__/ 
    """
    game_description = "VOICE OVER THE INTERCOM:\n\nWelcome to your first day at your new office job Employee 4053.\nPlease sign your name on our contract Employee 4053."
    print(game_title)
    print(game_description)
    player_name = input("\nENTER YOUR NAME: ")
    game_explanation = f"\nVOICE OVER THE INTERCOM:\n\nWelcome to your new office job {player_name}! You are going to be tasked with getting straight to work! \nGood luck {player_name}!"
    print(game_explanation)

    player1 = Player()

    while True:

        valid_choices = available_choices(choices, player1.points, player1.history)

        if not valid_choices:
            print(f"\nNo more choices available! Game Over. Final points: {player1.points}")
            break

        print(f"\nVOICE OVER THE INTERCOM:\n\nHmm.. what are you going to do {player_name}?\n\nCHOICES:")
        for choice_name in valid_choices:
            print(f" - {choice_name}")

        typed = input("\n").strip().lower()
        # Let the player type the choice in any capitalization
        player_choice = next((name for name in valid_choices if name.lower() == typed), typed)

        try:
            alive = apply_choice(player1, player_choice, choices, choices_results)
        except ValueError as e:
            print(f"\nInvalid choice ({e}). Please type the exact choice name.")
            continue

        print(f"\nYou chose: {player_choice}")

        # apply_choice returns ([], 0) when the player dies
        if not alive:
            print("\nYOU DIED. Employee 4053 has been... let go. GAME OVER.")
            break

        print(f"Points: {player1.points}")

        if player_choice in endings:
            print(f"\n{endings[player_choice]}")
            print(f"Final points: {player1.points}")
            break


if __name__ == "__main__":
    __main__()
