SILK ROAD TRADER
================
Team: Jovid, Muzaffar

HOW TO PLAY
-----------
Run:  python silk_road.py
(run it in a terminal like Command Prompt or VS Code, not IDLE, so the
colours show properly)

1. Type your name and choose a difficulty (1 Easy, 2 Medium, 3 Hard).
2. You start in Naryn. Every turn choose from the menu:
   1. Market        - see prices in this town
   2. Buy           - type the good (silk, tea, spices, felt, porcelain) and how many
   3. Sell          - sell goods you carry
   4. Travel        - pick a town; the list shows how many days the trip takes
                      (if you would arrive after your last day, the game warns you first)
   5. Upgrade cart  - pay coins to carry more goods
   6. Camel Bone Toss - bet coins on a number from 1 to 6
   7. Quit
3. Buy cheap, sell expensive. Silk, tea and porcelain are cheap in the east
   (Kashgar) and expensive in the west (Bukhara). Spices are the other way round.
   Felt is cheapest in Naryn.
4. Bandits, storms, a slipping horse, a kind traveller or a caravanserai can
   happen on the road.
5. When the days run out, your score = coins + value of your cargo.
   It is saved in high_scores.txt and the top 5 are shown.

BONUS CHALLENGES
----------------
1. Difficulty levels (our main challenge)
            Coins  Cargo  Days  Dangers  Cart price
   Easy      800    25     35    x0.5     10 / space
   Medium    500    20     30    x1.0     15 / space
   Hard      300    15     25    x1.5     20 / space

2. New place and new good
   - Bukhara, the next big Silk Road city west of Samarkand (about 270 km).
   - Porcelain, a Chinese luxury good. Cheap in Kashgar, expensive in Bukhara.
   - Travel days are worked out from the rough road distance between towns
     (km from Kashgar), with our caravan going 200 km a day. A real caravan
     only did about 30 km a day, but then one trip would take the whole game.

3. Bigger cart
   - Pay coins for each extra space, up to 40 spaces.
   - The price for 1, 5 and 10 spaces is shown before you choose.

4. Camel Bone Toss (gambling)
   - A camel bone with the numbers 1 to 6 carved on it. Pick a number and
     a bet, then the bone is tossed. If it lands on your number, your bet is
     doubled. If not, you lose half of your bet.

WHO WROTE WHICH FUNCTIONS
-------------------------
We planned the game and the game data (towns, prices, Bukhara, porcelain,
difficulty settings) together, and wrote main() together. The functions
were split between us:

Jovid:
   - random_road_event    (all the dangers and road events)
   - visit_cart_workshop  (bigger cart bonus)
   - pick_level           (choosing easy / medium / hard)
   - create_trader
   - print_trader_info
   - travel
   - travel_days
   - days_text

Muzaffar:
   - play_camel_bone_toss (Camel Bone Toss bonus)
   - calculate_final_score
   - save_to_scoreboard   (leaderboard)
   - print_scoreboard     (leaderboard)
   - generate_town_prices
   - display_market
   - get_valid_number
   - buy_goods
   - sell_goods

PROBLEMS WE HAD AND HOW WE SOLVED THEM
--------------------------------------
1. Organising our code
   In the beginning our code was very long and hard to follow, especially
   for someone who did not write it. After a lot of feedback from classmates
   and from AI, we split it into small functions with clear names, grouped
   them into sections (game data, setup, market, travel, bonuses, end of
   game) and added comments. Now it is much easier to read.

2. Colours in the terminal
   We wanted colours to make the banner look better and to show the levels
   in green, orange and red, but we did not know how to do it. After some
   research we found out about ANSI colour codes: you print a special code
   before the text to change the colour and a RESET code after it to change
   it back. We also found out that on Windows you need os.system("") to turn
   the colours on, and that IDLE does not show them.
