from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings

from .serializers import VMSerializer
from .views import get_proxmox


# ✅ 1. Get all VMs
@api_view(['GET'])
def vm_list(request):
    try:
        proxmox = get_proxmox()
        node = getattr(settings, "PROXMOX_NODE", "pve")

        vms = proxmox.resources.get(type="vm")

        # Filter VMs by node
        filtered_vms = [vm for vm in vms if vm.get("node") == node]

        serializer = VMSerializer(filtered_vms, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    except Exception as e:
        return Response(
            {"error": f"Failed to fetch VMs: {str(e)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# ✅ 2. Create VM
@api_view(['POST'])
def create_vm_api(request):
    try:
        proxmox = get_proxmox()
        node = getattr(settings, "PROXMOX_NODE", "pve")

        name = request.data.get("name")
        vmid = request.data.get("vmid")
        memory = request.data.get("memory")
        cores = request.data.get("cores")

        # Basic validation
        if not all([name, vmid, memory, cores]):
            return Response(
                {"error": "Missing required fields"},
                status=status.HTTP_400_BAD_REQUEST
            )

        proxmox.nodes(node).qemu().create(
            vmid=vmid,
            name=name,
            memory=memory,
            cores=cores
        )

        return Response(
            {"message": "VM created successfully"},
            status=status.HTTP_201_CREATED
        )

    except Exception as e:
        return Response(
            {"error": f"Failed to create VM: {str(e)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# ✅ 3. Start VM
@api_view(['POST'])
def start_vm_api(request, vmid):
    try:
        proxmox = get_proxmox()
        node = getattr(settings, "PROXMOX_NODE", "pve")

        proxmox.nodes(node).qemu(vmid).status.start().post()

        return Response(
            {"message": f"VM {vmid} started successfully"},
            status=status.HTTP_200_OK
        )

    except Exception as e:
        return Response(
            {"error": f"Failed to start VM {vmid}: {str(e)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# ✅ 4. Stop VM
@api_view(['POST'])
def stop_vm_api(request, vmid):
    try:
        proxmox = get_proxmox()
        node = getattr(settings, "PROXMOX_NODE", "pve")

        proxmox.nodes(node).qemu(vmid).status.stop().post()

        return Response(
            {"message": f"VM {vmid} stopped successfully"},
            status=status.HTTP_200_OK
        )

    except Exception as e:
        return Response(
            {"error": f"Failed to stop VM {vmid}: {str(e)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )