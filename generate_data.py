"""Generate the sample data files for the tool rental system.
"""

import random
from datetime import date, timedelta

random.seed(1984)


def write_file(file_name, header, rows):
    with open(file_name, "w") as file:
        file.write(",".join(header) + "\n")
        for row in rows:
            file.write(",".join(row) + "\n")


#customers
subscriptions = [
    # the 8 customers supplied with the coursework
    ["abcd", "Basic", "2025-11-15", "2029-11-30"],
    ["irxb", "Basic", "2024-05-02", "2028-05-17"],
    ["jyqf", "Basic", "2025-07-24", "2029-08-08"],
    ["pgng", "Basic", "2023-02-08", "2027-02-23"],
    ["efgh", "Premium", "2023-01-14", "2027-04-23"],
    ["mfie", "Premium", "2024-05-07", "2028-12-14"],
    ["fuhy", "Premium", "2025-10-02", "2029-01-06"],
    ["lbro", "Premium", "2024-07-09", "2028-07-24"],


    ["1234", "Basic", "2025-03-10", "2028-03-09"],
    ["2222", "Premium", "2024-09-01", "2027-08-31"],
    ["3456", "Basic", "2025-12-15", "2027-01-14"],
    ["4821", "Premium", "2025-06-20", "2027-06-19"],
    ["5555", "Basic", "2023-01-10", "2025-01-09"],
]
write_file("Subscription_Info.txt",
           ["CustomerID", "SubscriptionType", "StartDate", "EndDate"],
           subscriptions)

#tools
# name, size, purchase price in pounds, number of copies owned
tool_types = [
    ["Toolbox", "Small", 20, 2],
    ["Cordless Drill", "Medium", 85, 4],
    ["Hammer Drill", "Medium", 130, 2],
    ["Circular Saw", "Medium", 110, 3],
    ["Jigsaw", "Small", 60, 2],
    ["Chainsaw", "Medium", 180, 3],
    ["Jackhammer", "Large", 450, 2],
    ["Angle Grinder", "Medium", 70, 3],
    ["Belt Sander", "Medium", 95, 2],
    ["Orbital Sander", "Small", 55, 3],
    ["Paint Sprayer", "Medium", 120, 2],
    ["Pressure Washer", "Large", 250, 3],
    ["Hedge Trimmer", "Medium", 90, 3],
    ["Lawn Mower", "Large", 220, 2],
    ["Wheelbarrow", "Large", 65, 2],
    ["Step Ladder", "Medium", 75, 3],
    ["Extension Ladder", "Large", 140, 2],
    ["Wallpaper Steamer", "Medium", 60, 2],
    ["Tile Cutter", "Large", 160, 2],
    ["Cement Mixer", "Large", 320, 2],
    ["Wet and Dry Vacuum", "Medium", 100, 2],
]

tools = [
    ["1", "Toolbox", "Small", "20", "2026-08-01"],
    ["2", "Bulldozer", "Large", "3000", "2026-08-02"],
    ["3", "Stump Grinder", "Medium", "1000", "2026-08-03"],
]
for name, size, price, copies in tool_types:
    bought = date(2026, 1, 5) + timedelta(days=random.randint(0, 200))
    for _ in range(copies):
        tool_id = str(len(tools) + 1)
        tools.append([tool_id, name, size, str(price), str(bought)])
write_file("Tool_Info.txt",
           ["ID", "Name", "Size", "PurchasePrice", "PurchaseDate"], tools)

#rental history
# These tools are rented less often
UNPOPULAR = ["Bulldozer", "Stump Grinder", "Cement Mixer", "Tile Cutter",
             "Wallpaper Steamer"]
LAST_RETURN = date(2026, 12, 20)    # finished rentals all end by this day
customers = ["abcd", "irxb", "jyqf", "pgng", "efgh", "mfie", "fuhy", "lbro",
             "1234", "2222", "3456", "4821"]    # 5555 is expired: no rentals

free_from = {}      # tool ID -> first day the tool can be rented again
busy_until = {}     # customer ID -> day their latest rental ended
for customer in customers:
    busy_until[customer] = date(2026, 1, 1)
weights = []        # how likely each tool is to be picked
for tool in tools:
    free_from[tool[0]] = date.fromisoformat(tool[4])
    if tool[1] in UNPOPULAR:
        weights.append(1)
    else:
        weights.append(5)


rentals = []
while len(rentals) < 70:
    # Always pick the customer who has been free the longest
    customer = min(customers, key=lambda c: busy_until[c])
    valid_tools = []
    valid_weights = []
    for tool, w in zip(tools, weights):
        earliest = max(free_from[tool[0]], busy_until[customer])
        if earliest + timedelta(days=2) <= LAST_RETURN:
            valid_tools.append(tool)
            valid_weights.append(w)
    if not valid_tools:
        break  # safety exit so it can never hang

    tool = random.choices(valid_tools, valid_weights)[0]
    earliest = max(free_from[tool[0]], busy_until[customer])
    days_left = (LAST_RETURN - earliest).days
    gap = random.randint(1, min(7, days_left - 1))
    start = earliest + timedelta(days=gap)
    duration = random.randint(1, min(14, (LAST_RETURN - start).days))
    end = start + timedelta(days=duration)

    rentals.append([tool[1], str(start), str(end), customer, tool[0]])
    free_from[tool[0]] = end
    busy_until[customer] = end

# Six tools are still out (empty return date). irxb is a Basic customer

out_customers = ["irxb", "irxb", "efgh", "efgh", "2222", "1234"]
popular_tools = [tool for tool in tools if tool[1] not in UNPOPULAR]
out_tools = random.sample(popular_tools, len(out_customers))
for tool, customer in zip(out_tools, out_customers):
    start = date(2026, 12, 21) + timedelta(days=random.randint(0, 8))
    rentals.append([tool[1], str(start), "", customer, tool[0]])


def rental_date(rental):
    return rental[1]


rentals.sort(key=rental_date)
write_file("Rental_History.txt",
           ["Name", "RentalDate", "ReturnDate", "CustomerID", "ToolID"],
           rentals)

#bookings
classes = ["Painting & Decorating", "Landscape Gardening", "Basic Plumbing",
           "Tiling for Beginners", "Furniture Restoration", "Wallpapering",
           "Woodworking Basics", "Fencing and Decking", "Bricklaying",
           "Electrical Safety"]
slots = ["9am-1pm", "2pm-6pm"]

bookings = []
for number in range(24):
    day = date(2026, 11, 2) + timedelta(days=number * 5)
    bookings.append([classes[number % len(classes)], str(day),
                     slots[number % len(slots)]])
write_file("Booking.txt", ["DIYClass", "BookingDate", "Time"], bookings)

print("Written:", len(subscriptions), "customers,", len(tools), "tools,",
      len(rentals), "rentals,", len(bookings), "bookings")
