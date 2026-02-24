from django.shortcuts import render, redirect, get_object_or_404
from .models import LoRaMessage, ThermalData, Node

# -----------------------------
# DELETE SINGLE MESSAGE
# -----------------------------
def delete_message(request, message_id):
    if request.method == "POST":
        msg = get_object_or_404(LoRaMessage, id=message_id)
        msg.delete()
    return redirect("dashboard")

# -----------------------------
# DELETE ALL MESSAGES
# -----------------------------
def delete_all_messages(request):
    if request.method == "POST":
        LoRaMessage.objects.all().delete()
    return redirect("dashboard")

# -----------------------------
# DASHBOARD
# -----------------------------
def dashboard(request):
    messages = LoRaMessage.objects.order_by("-timestamp")[:20]

    thermal_list = []
    node_ids = ThermalData.objects.values_list("node_id", flat=True).distinct()

    for node in node_ids:
        latest = (
            ThermalData.objects
            .filter(node_id=node)
            .order_by("-timestamp")
            .first()
        )
        if latest:
            thermal_list.append(latest)

    nodes = Node.objects.all()

    return render(request, "dashboard.html", {
        "messages": messages,
        "thermal_list": thermal_list,
        "nodes": nodes,
    })

#   Pages
def thermal_page(request):
    thermal_list = []
    node_ids = ThermalData.objects.values_list("node_id", flat=True).distinct()

    for node in node_ids:
        latest = ThermalData.objects.filter(node_id=node).order_by("-timestamp").first()
        if latest:
            thermal_list.append(latest)

    return render(request, "thermal.html", {
        "thermal_list": thermal_list
    })


def messages_page(request):
    messages = LoRaMessage.objects.order_by("-timestamp")
    return render(request, "messages.html", {
        "messages": messages
    })


def nodes_page(request):
    nodes = Node.objects.all()
    return render(request, "nodes.html", {
        "nodes": nodes
    })