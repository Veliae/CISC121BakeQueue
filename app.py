
# BakeQueue - Bakery Order Organizer

import html
import os
import math
import gradio as gr


# Calculate the required preparation start time
def calculate_start_time(pickup, prep):

    # Separate hours and minutes
    hours, minutes = pickup.split(":")

    # Convert pickup time into total minutes
    pickup_minutes = int(hours) * 60 + int(minutes)

    # Subtract preparation duration
    start_time = pickup_minutes - prep

    return start_time



# Divide orders into smaller groups
def merge_sort(orders, steps):

    # Base case
    if len(orders) <= 1:
        return orders

    mid = len(orders) // 2

    left_half = orders[:mid]
    right_half = orders[mid:]

    # Record the splitting step
    steps.append({
        "action": "Split",
        "left": left_half.copy(),
        "right": right_half.copy(),
        "result": []
    })

    # Recursively sort both halves
    left = merge_sort(left_half, steps)
    right = merge_sort(right_half, steps)

    return merge(left, right, steps)


# Combine two sorted groups
def merge(left, right, steps):

    result = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):

        # Record which orders are being compared
        steps.append({
            "action": "Compare",
            "left": [left[i]],
            "right": [right[j]],
            "result": result.copy()
        })

        # Select the order with the earlier start time
        if left[i]["start"] <= right[j]["start"]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

        # Record the selected order
        steps.append({
            "action": "Select",
            "left": left[i:],
            "right": right[j:],
            "result": result.copy()
        })

    # Add remaining orders
    result.extend(left[i:])
    result.extend(right[j:])

    # Record the completed merge
    steps.append({
        "action": "Merge",
        "left": left.copy(),
        "right": right.copy(),
        "result": result.copy()
    })

    return result



# Validate bakery order information
def validate_order(item, pickup, prep):

    if not item or item.strip() == "":
        raise ValueError("Please enter a bakery item.")

    parts = pickup.strip().split(":")

    if len(parts) != 2:
        raise ValueError("Use HH:MM format, such as 14:00.")

    if not parts[0].isdigit() or not parts[1].isdigit():
        raise ValueError("Pickup time must contain numbers.")

    if len(parts[0]) != 2 or len(parts[1]) != 2:
        raise ValueError("Use HH:MM format, such as 09:30.")

    hours = int(parts[0])
    minutes = int(parts[1])

    if hours < 0 or hours > 23:
        raise ValueError("Hours must be between 00 and 23.")

    if minutes < 0 or minutes > 59:
        raise ValueError("Minutes must be between 00 and 59.")

    if prep is None or not math.isfinite(prep) or prep <= 0:
        raise ValueError("Preparation time must be positive.")

    if prep != int(prep):
        raise ValueError("Enter preparation time in whole minutes.")

    if calculate_start_time(pickup, prep) < 0:
        raise ValueError("Preparation must start within the same day.")

# Convert total minutes into readable time
def format_time(total_minutes):

    hours = int(total_minutes) // 60
    minutes = int(total_minutes) % 60

    if hours >= 12:
        period = "PM"
    else:
        period = "AM"

    hours = hours % 12

    if hours == 0:
        hours = 12

    return f"{hours}:{minutes:02d} {period}"


# Create a new bakery order
def create_order(order_id, item, pickup, prep):

    validate_order(item, pickup, prep)

    start = calculate_start_time(pickup, prep)

    order = {
        "id": order_id,
        "item": item,
        "pickup": pickup,
        "prep": int(prep),
        "start": int(start)
    }

    return order


# Convert bakery orders into table rows
def display_orders(orders):

    rows = []

    for order in orders:
        rows.append([
            order["id"],
            order["item"],
            order["pickup"],
            order["prep"],
            format_time(order["start"])
        ])

    return rows


# Add a new order
def add_order(item, pickup, prep, orders):

    try:
        order = create_order(
            len(orders) + 1,
            item,
            pickup,
            prep
        )

        orders = orders + [order]

        return orders, display_orders(orders), "Order added successfully!"

    except ValueError as error:
        return orders, display_orders(orders), str(error)


# Load example bakery orders
def load_samples():

    orders = [
        create_order(1, "Chocolate Cake", "14:00", 180),
        create_order(2, "Cookies", "12:00", 30),
        create_order(3, "Croissants", "13:00", 150),
        create_order(4, "Cupcakes", "12:30", 60)
    ]

    return orders, display_orders(orders), "Sample orders loaded!"

# Remove all orders
def clear_orders():

    return [], [], "All orders cleared."



# Sort bakery orders and record the simulation
def organize_orders(orders):

    if len(orders) == 0:
        return [], "Please add at least one bakery order.", [], 0, show_step([], 0)

    steps = []

    # Record the original order list
    steps.append({
        "action": "Start",
        "left": orders.copy(),
        "right": [],
        "result": []
    })

    # Run Merge Sort
    sorted_orders = merge_sort(orders, steps)

    # Record the final sorted list
    steps.append({
        "action": "Complete",
        "left": [],
        "right": [],
        "result": sorted_orders.copy()
    })

    message = (
        f"Successfully organized {len(orders)} orders.\n\n"
        f"Prepare {sorted_orders[0]['item']} first at "
        f"{format_time(sorted_orders[0]['start'])}."
    )

    return (
        display_orders(sorted_orders),
        message,
        steps,
        0,
        show_step(steps, 0)
    )

# Create visual cards for bakery orders
def order_cards(orders, color):

    cards = ""

    for order in orders:

        item = html.escape(order["item"])
        start = format_time(order["start"])

        cards += f"""
        <div style="
            background-color: {color};
            color: #594438;
            padding: 15px;
            margin: 5px;
            border-radius: 12px;
            min-width: 130px;
            text-align: center;
        ">
            <small>Order #{order["id"]}</small>
            <br>
            <strong>{item}</strong>
            <br>
            {start}
        </div>
        """

    if len(orders) == 0:
        return "<p>No orders</p>"

    return f"""
    <div style="display: flex; flex-wrap: wrap;">
        {cards}
    </div>
    """


# Display the current sorting step
def show_step(steps, index):

    if len(steps) == 0:
        return "<p>Start Merge Sort to see the simulation.</p>"

    step = steps[index]
    action = step["action"]

    descriptions = {
        "Start": "These are the original unsorted bakery orders.",
        "Split": "Divide the orders into two smaller groups.",
        "Compare": "Compare the required start times of two orders.",
        "Select": "Select the order with the earlier start time.",
        "Merge": "Combine both groups into one sorted group.",
        "Complete": "All bakery orders are now sorted."
    }

    left_color = "#F8E7D5"
    right_color = "#F3D5E2"
    result_color = "#DCE8D5"

    # Highlight orders being compared
    if action == "Compare":
        left_color = "#F8E4A5"
        right_color = "#F8E4A5"

    progress = ((index + 1) / len(steps)) * 100

    return f"""
    <div style="padding: 15px;">

        <h2>Step {index + 1} of {len(steps)}: {action}</h2>

        <div style="
            background: #D5D5D5;
            border-radius: 10px;
            height: 10px;
        ">
            <div style="
                background: #A8B99C;
                width: {progress}%;
                height: 10px;
                border-radius: 10px;
            "></div>
        </div>

        <p>{descriptions[action]}</p>

        <h3>Left Group</h3>
        {order_cards(step["left"], left_color)}

        <h3>Right Group</h3>
        {order_cards(step["right"], right_color)}

        <h3>Merged Result</h3>
        {order_cards(step["result"], result_color)}

    </div>
    """


# Move to the next sorting step
def next_step(steps, index):

    if len(steps) == 0:
        return 0, show_step(steps, 0)

    if index < len(steps) - 1:
        index += 1

    return index, show_step(steps, index)


# Move to the previous sorting step
def previous_step(steps, index):

    if index > 0:
        index -= 1

    return index, show_step(steps, index)


# Reset outdated sorting results
def reset_simulation():

    return [], "", [], 0, show_step([], 0)


# Bakery theme: explicit colors for both light and dark modes.
bakery_theme = gr.themes.Soft(
    primary_hue="pink", secondary_hue="green", neutral_hue="stone"
)

bakery_css = """
.gradio-container {
    max-width: 1200px !important;
    margin: auto !important;
    background: #FAF4EC !important;
    --body-background-fill: #FAF4EC !important;
    --body-text-color: #594438 !important;
    --block-background-fill: #FFFDF9 !important;
    --block-label-text-color: #594438 !important;
    --block-title-text-color: #594438 !important;
    --input-background-fill: #FFFFFF !important;
    --input-text-color: #594438 !important;
    --background-fill-primary: #FFFDF9 !important;
    --background-fill-secondary: #F8F1E7 !important;
    --border-color-primary: #E8D5C4 !important;
    color: #594438 !important;
}
#bakery-header {
    background: #F5DCE6;
    border: 1px solid #E8B4C8;
    border-radius: 20px;
    padding: 30px;
    text-align: center;
    margin-bottom: 20px;
    color: #594438;
}
#bakery-header h1 { color: #594438; font-size: 42px; }
#bakery-header p { color: #795548; }
.gradio-container button { border-radius: 12px !important; }
#add-button, #add-button button {
    background: #D99AB5 !important;
    color: #482A38 !important;
    border: none !important;
}
#sort-button, #sort-button button {
    background: #A8B99C !important;
    color: #263D25 !important;
    border: none !important;
}
"""

# Create the Gradio interface
with gr.Blocks(title="BakeQueue") as demo:

    # Store information for each user session
    orders_state = gr.State([])
    steps_state = gr.State([])
    step_index = gr.State(0)

    gr.HTML("""
    <div id="bakery-header">
        <h1>🧁 BakeQueue</h1>
        <p>A little organization for a sweeter day.</p>
        <p>Bakery Order Organizer &amp; Merge Sort Visualizer</p>
    </div>
    """)

    gr.Markdown(
        "Organize bakery orders by their required "
        "preparation start times using Merge Sort."
    )

    gr.Markdown("## 1. Add Bakery Orders")

    with gr.Row():

        item_input = gr.Textbox(
            label="Bakery Item",
            placeholder="e.g. Chocolate Cake"
        )

        pickup_input = gr.Textbox(
            label="Pickup Time (HH:MM)",
            placeholder="e.g. 14:00"
        )

        prep_input = gr.Number(
            label="Preparation Time (minutes)",
            value=30
        )

    add_button = gr.Button(
        "Add Order",
        variant="primary",
        elem_id="add-button"
    )

    status = gr.Markdown()

    gr.Markdown("## 2. Current Bakery Orders")

    orders_table = gr.Dataframe(
        headers=[
            "Order ID",
            "Bakery Item",
            "Pickup Time",
            "Prep (min)",
            "Required Start"
        ],
        interactive=False
    )

    with gr.Row():

        sample_button = gr.Button("Load Sample Orders")
        clear_button = gr.Button("Clear Orders")

    sort_button = gr.Button(
        "Start Merge Sort",
        variant="primary",
        elem_id="sort-button"
    )

    gr.Markdown("## 3. Merge Sort Visualization")

    gr.Markdown(
        "Cream = Left group | Pink = Right group | "
        "Yellow = Comparing | Green = Merged result"
    )

    visualization = gr.HTML(
        "<p>Start Merge Sort to see the simulation.</p>"
    )

    with gr.Row():

        previous_button = gr.Button("Previous Step")
        next_button = gr.Button("Next Step")

    gr.Markdown("## 4. Final Preparation Queue")

    result_table = gr.Dataframe(
        headers=[
            "Order ID",
            "Bakery Item",
            "Pickup Time",
            "Prep (min)",
            "Required Start"
        ],
        interactive=False
    )

    result_message = gr.Markdown()

    # Add a bakery order
    add_event = add_button.click(
        fn=add_order,
        inputs=[
            item_input,
            pickup_input,
            prep_input,
            orders_state
        ],
        outputs=[
            orders_state,
            orders_table,
            status
        ]
    )

    # Load sample orders
    sample_event = sample_button.click(
        fn=load_samples,
        outputs=[
            orders_state,
            orders_table,
            status
        ]
    )

    # Clear all orders
    clear_event = clear_button.click(
        fn=clear_orders,
        outputs=[
            orders_state,
            orders_table,
            status
        ]
    )

    # Reset previous results when orders change
    reset_outputs = [
        result_table,
        result_message,
        steps_state,
        step_index,
        visualization
    ]

    add_event.then(
        fn=reset_simulation,
        outputs=reset_outputs
    )

    sample_event.then(
        fn=reset_simulation,
        outputs=reset_outputs
    )

    clear_event.then(
        fn=reset_simulation,
        outputs=reset_outputs
    )

    # Run Merge Sort
    sort_button.click(
        fn=organize_orders,
        inputs=[orders_state],
        outputs=[
            result_table,
            result_message,
            steps_state,
            step_index,
            visualization
        ]
    )

    # Navigate forward
    next_button.click(
        fn=next_step,
        inputs=[steps_state, step_index],
        outputs=[step_index, visualization]
    )

    # Navigate backward
    previous_button.click(
        fn=previous_step,
        inputs=[steps_state, step_index],
        outputs=[step_index, visualization]
    )


# Launch the application
if __name__ == "__main__":
    demo.launch(theme=bakery_theme, css=bakery_css,
                server_name="0.0.0.0",
                server_port=int(os.environ.get("PORT", "7860")))
