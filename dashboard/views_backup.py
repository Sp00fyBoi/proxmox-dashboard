from django.shortcuts import render, redirect
from django.contrib import messages
from django.conf import settings
from proxmoxer import ProxmoxAPI
from .forms import VMCreateForm


def get_proxmox():
    return ProxmoxAPI(
        settings.PROXMOX_HOST,
        user=settings.PROXMOX_USER,
        password=settings.PROXMOX_PASSWORD,
        port=int(settings.PROXMOX_PORT),
        verify_ssl=str(settings.PROXMOX_VERIFY_SSL).lower() == "true",
    )


def dashboard_home(request):
    proxmox = get_proxmox()
    node = settings.PROXMOX_NODE

    vms = []
    try:
        resources = proxmox.cluster.resources.get(type="vm")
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


def create_vm(request):
    if request.method == "POST":
        form = VMCreateForm(request.POST)
        if form.is_valid():
            proxmox = get_proxmox()
            node = settings.PROXMOX_NODE

            name = form.cleaned_data["name"]
            vmid = form.cleaned_data["vmid"]
            memory = form.cleaned_data["memory"]
            cores = form.cleaned_data["cores"]
            disk_size = form.cleaned_data["disk_size"]

            try:
                proxmox.nodes(node).qemu.create(
                    vmid=vmid,
                    name=name,
                    memory=memory,
                    cores=cores
                )
                messages.success(request, f"VM {name} created successfully.")
                return redirect("dashboard_home")
            except Exception as e:
                messages.error(request, f"Failed to create VM: {e}")
    else:
        form = VMCreateForm()

    return render(request, "dashboard/create_vm.html", {"form": form})


def start_vm(request, vmid):
    proxmox = get_proxmox()
    node = settings.PROXMOX_NODE
    try:
        proxmox.nodes(node).qemu(vmid).status.start.post()
        messages.success(request, f"VM {vmid} started.")
    except Exception as e:
        messages.error(request, f"Failed to start VM {vmid}: {e}")
    return redirect("dashboard_home")


def stop_vm(request, vmid):
    proxmox = get_proxmox()
    node = settings.PROXMOX_NODE
    try:
        proxmox.nodes(node).qemu(vmid).status.stop.post()
        messages.success(request, f"VM {vmid} stopped.")
    except Exception as e:
        messages.error(request, f"Failed to stop VM {vmid}: {e}")
    return redirect("dashboard_home")