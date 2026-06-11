from django.shortcuts import render, redirect
from django.contrib import messages
from django.conf import settings
from .forms import VMCreateForm
from services.mock_proxmox import MockProxmox
# from rest_framework.decorators import api_view
# from rest_framework.response import Response
# from  rest_framework import status




# @api_view(['POST'])
# def get_proxmox(request):
#     try:
#         return Response({"message": "Mock Proxmox API is working!"},status=status.HTTP_200_OK)
#     except Exception as e:
#         return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    
# ✅ Use mock instead of real Proxmox
def get_proxmox():
    return MockProxmox()


# ✅ Dashboard - List VMs
def dashboard_home(request):
    proxmox = get_proxmox()
    node = getattr(settings, "PROXMOX_NODE", "pve")

    vms = []
    try:
        # ✅ Mock-compatible call
        resources = proxmox.resources.get(type="vm")

        for vm in resources:
            if vm.get("node") == node:
                vms.append(vm)

    except Exception as e:
        messages.error(request, f"Error loading VMs: {e}")

    total_vms = len(vms)
    running_vms = len([vm for vm in vms if vm.get("status") == "running"])
    stopped_vms = total_vms - running_vms

    form = VMCreateForm()

    return render(request, "dashboard/home.html", {
        "vms": vms,
        "total_vms": total_vms,
        "running_vms": running_vms,
        "stopped_vms": stopped_vms,
        "form": form
    })


# ✅ Create VM
def create_vm(request):
    if request.method == "POST":
        form = VMCreateForm(request.POST)

        if form.is_valid():
            proxmox = get_proxmox()
            node = getattr(settings, "PROXMOX_NODE", "pve")

            name = form.cleaned_data["name"]
            vmid = form.cleaned_data["vmid"]
            memory = form.cleaned_data["memory"]
            cores = form.cleaned_data["cores"]
            disk_size = form.cleaned_data["disk_size"]  # kept for future use

            try:
                proxmox.nodes(node).qemu().create(
                    vmid=vmid,
                    name=name,
                    memory=memory,
                    cores=cores
                )

                messages.success(request, f"✅ VM '{name}' created successfully.")
                return redirect("dashboard_home")

            except Exception as e:
                messages.error(request, f"❌ Failed to create VM: {e}")

    else:
        form = VMCreateForm()

    return render(request, "dashboard/create_vm.html", {"form": form})


# ✅ Start VM
def start_vm(request, vmid):
    proxmox = get_proxmox()
    node = getattr(settings, "PROXMOX_NODE", "pve")

    try:
        proxmox.nodes(node).qemu(vmid).status.start().post()
        messages.success(request, f"✅ VM {vmid} started.")

    except Exception as e:
        messages.error(request, f"❌ Failed to start VM {vmid}: {e}")

    return redirect("dashboard_home")


# ✅ Stop VM
def stop_vm(request, vmid):
    proxmox = get_proxmox()
    node = getattr(settings, "PROXMOX_NODE", "pve")

    try:
        proxmox.nodes(node).qemu(vmid).status.stop().post()
        messages.success(request, f"✅ VM {vmid} stopped.")

    except Exception as e:
        messages.error(request, f"❌ Failed to stop VM {vmid}: {e}")

    return redirect("dashboard_home")