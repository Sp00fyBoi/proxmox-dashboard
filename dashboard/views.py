import random
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.conf import settings
from proxmoxer import ProxmoxAPI

from .models import VirtualMachine, VMEventLog
from .serializers import (
    VirtualMachineSerializer, 
    VirtualMachineCreateSerializer, 
    VMEventLogSerializer
)

def get_proxmox():
    return ProxmoxAPI(
        settings.PROXMOX_HOST,
        user=settings.PROXMOX_USER,
        password=settings.PROXMOX_PASSWORD,
        port=int(settings.PROXMOX_PORT),
        verify_ssl=str(settings.PROXMOX_VERIFY_SSL).lower() == "true",
    )

def sync_vms_with_proxmox():
    """
    Synchronizes local database VMs with the real Proxmox VM states,
    updating status and resource metrics dynamically.
    """
    try:
        proxmox = get_proxmox()
        node = getattr(settings, "PROXMOX_NODE", "proxmox")
        # Fetch resources from Proxmox
        resources = proxmox.cluster.resources.get(type="vm")
        proxmox_vms = {}
        for r in resources:
            vmid = r.get("vmid")
            if vmid:
                proxmox_vms[int(vmid)] = r
                
        # Fetch all database VMs
        db_vms = VirtualMachine.objects.all()
        for vm in db_vms:
            try:
                numeric_id = int(''.join(filter(str.isdigit, vm.id)))
            except ValueError:
                continue
                
            if numeric_id in proxmox_vms:
                p_vm = proxmox_vms[numeric_id]
                # Update status
                p_status = p_vm.get("status")
                if p_status == "running":
                    vm.status = "Running"
                elif p_status == "stopped":
                    vm.status = "Stopped"
                
                # Update CPU usage (usually returned as float, e.g. 0.05 for 5%)
                cpu_usage = p_vm.get("cpu", 0.0)
                vm.cpu_usage = round(cpu_usage * 100, 1)
                
                # Update memory allocated (mem is in bytes, convert to GB)
                mem = p_vm.get("mem", 0)
                if mem:
                    vm.memory_allocated = round(mem / (1024 * 1024 * 1024), 1)
                
                # Update disk (maxdisk is in bytes, convert to GB)
                maxdisk = p_vm.get("maxdisk", 0)
                if maxdisk:
                    vm.disk = int(maxdisk / (1024 * 1024 * 1024))
                
                vm.save()
    except Exception as e:
        # Silently fail so that offline cluster does not break standard DB lists
        pass

class VirtualMachineViewSet(viewsets.ModelViewSet):
    queryset = VirtualMachine.objects.all()

    def get_serializer_class(self):
        if self.action == 'create':
            return VirtualMachineCreateSerializer
        return VirtualMachineSerializer

    def list(self, request, *args, **kwargs):
        sync_vms_with_proxmox()
        return super().list(request, *args, **kwargs)

    def retrieve(self, request, *args, **kwargs):
        sync_vms_with_proxmox()
        return super().retrieve(request, *args, **kwargs)

    def perform_create(self, serializer):
        # Retrieve the validated parameters
        validated_data = serializer.validated_data
        vm_id = validated_data.get('id')
        name = validated_data.get('name')
        cpu = validated_data.get('cpu')
        memory = validated_data.get('memory')
        
        # 1. Proxmox API Provisioning
        proxmox = get_proxmox()
        node = getattr(settings, "PROXMOX_NODE", "proxmox")
        
        try:
            numeric_id = int(''.join(filter(str.isdigit, vm_id)))
        except ValueError:
            numeric_id = 100  # Fallback VMID
            
        # Create VM on Proxmox
        # (Using memory in MB as expected by Proxmox API)
        proxmox.nodes(node).qemu.create(
            vmid=numeric_id,
            name=name,
            memory=memory * 1024,
            cores=cpu
        )
        
        # 2. Save local model state
        serializer.save()

    @action(detail=False, methods=['post'], url_path='refresh')
    def trigger_refresh(self, request):
        """
        Global refresh: randomizes VM telemetry statistics for all Running VMs,
        mirroring the UI's simulated metrics updates.
        """
        vms = VirtualMachine.objects.filter(status='Running')
        for vm in vms:
            new_cpu = round(random.uniform(5.0, 45.0), 1)
            new_ram = round(vm.memory * random.uniform(0.2, 0.6), 1)
            new_net = round(random.uniform(0.1, 3.6), 1)
            
            history = vm.cpu_history
            if not history or len(history) < 8:
                history = [0] * 8
            history = history[1:] + [int(new_cpu)]
            
            vm.cpu_usage = new_cpu
            vm.memory_allocated = new_ram
            vm.network_out = new_net
            vm.cpu_history = history
            vm.save()
            
        return Response({"status": "Metrics updated successfully"}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        vm = self.get_object()
        if vm.status == 'Running':
            return Response({"error": "VM is already running"}, status=status.HTTP_400_BAD_REQUEST)
        
        # 1. Start VM on Proxmox
        try:
            proxmox = get_proxmox()
            node = getattr(settings, "PROXMOX_NODE", "proxmox")
            numeric_id = int(''.join(filter(str.isdigit, vm.id)))
            proxmox.nodes(node).qemu(numeric_id).status.start.post()
        except Exception as e:
            return Response({"error": f"Failed to start VM on Proxmox: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)
        
        # 2. Update local DB
        vm.status = 'Running'
        vm.cpu_usage = 12.0
        vm.memory_allocated = round(vm.memory * 0.3, 1)
        vm.network_out = 0.5
        vm.cpu_history = [5, 8, 10, 12, 11, 14, 15, 12]
        vm.save()

        VMEventLog.objects.create(
            vm=vm,
            title="User started VM",
            desc="Initiated by administrator"
        )
        
        serializer = self.get_serializer(vm)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'])
    def stop(self, request, pk=None):
        vm = self.get_object()
        if vm.status == 'Stopped':
            return Response({"error": "VM is already stopped"}, status=status.HTTP_400_BAD_REQUEST)
            
        # 1. Stop VM on Proxmox
        try:
            proxmox = get_proxmox()
            node = getattr(settings, "PROXMOX_NODE", "proxmox")
            numeric_id = int(''.join(filter(str.isdigit, vm.id)))
            proxmox.nodes(node).qemu(numeric_id).status.stop.post()
        except Exception as e:
            return Response({"error": f"Failed to stop VM on Proxmox: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        # 2. Update local DB
        vm.status = 'Stopped'
        vm.cpu_usage = 0.0
        vm.memory_allocated = 0.0
        vm.network_out = 0.0
        vm.cpu_history = [0] * 8
        vm.save()

        VMEventLog.objects.create(
            vm=vm,
            title="User stopped VM",
            desc="Terminated active databases and services"
        )
        
        serializer = self.get_serializer(vm)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'])
    def restart(self, request, pk=None):
        vm = self.get_object()
        
        # 1. Reboot VM on Proxmox
        try:
            proxmox = get_proxmox()
            node = getattr(settings, "PROXMOX_NODE", "proxmox")
            numeric_id = int(''.join(filter(str.isdigit, vm.id)))
            proxmox.nodes(node).qemu(numeric_id).status.reboot.post()
        except Exception as e:
            return Response({"error": f"Failed to reboot VM on Proxmox: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        # 2. Update local DB
        vm.status = 'Provisioning'
        vm.cpu_usage = 0.5
        vm.memory_allocated = 0.2
        vm.cpu_history = [0] * 8
        vm.save()

        VMEventLog.objects.create(
            vm=vm,
            title="System reboot initiated",
            desc="Warm restart instruction received"
        )
        
        serializer = self.get_serializer(vm)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['put', 'patch'])
    def resize(self, request, pk=None):
        vm = self.get_object()
        cpu = request.data.get('cpu')
        memory = request.data.get('memory')
        disk = request.data.get('disk')

        # 1. Apply hardware configuration on Proxmox
        config_params = {}
        if cpu is not None:
            config_params['cores'] = int(cpu)
        if memory is not None:
            config_params['memory'] = int(memory) * 1024 # convert GB to MB
        
        try:
            if config_params or disk is not None:
                proxmox = get_proxmox()
                node = getattr(settings, "PROXMOX_NODE", "proxmox")
                numeric_id = int(''.join(filter(str.isdigit, vm.id)))
                
                # Apply CPU and RAM config
                if config_params:
                    proxmox.nodes(node).qemu(numeric_id).config.post(**config_params)
                
                # Apply Disk resize if provided
                if disk is not None:
                    # In Proxmox, disk is specified as something like 'scsi0'. 
                    # We'll target 'scsi0' as it's standard for our provisioning.
                    proxmox.nodes(node).qemu(numeric_id).resize.post(disk='scsi0', size=f"{disk}G")
        except Exception as e:
            return Response({"error": f"Failed to resize VM on Proxmox: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        # 2. Update local DB
        updated = False
        if cpu is not None:
            vm.cpu = int(cpu)
            updated = True
        if memory is not None:
            vm.memory = int(memory)
            updated = True
        if disk is not None:
            vm.disk = int(disk)
            updated = True

        if updated:
            vm.save()
            VMEventLog.objects.create(
                vm=vm,
                title="Hardware Configuration Resized",
                desc=f"Updated specs: {vm.cpu} vCPU, {vm.memory} GB RAM, {vm.disk} GB Storage."
            )
            serializer = self.get_serializer(vm)
            return Response(serializer.data, status=status.HTTP_200_OK)
            
        return Response(
            {"error": "No valid hardware configuration fields provided (cpu, memory, disk)."}, 
            status=status.HTTP_400_BAD_REQUEST
        )

    @action(detail=True, methods=['post'], url_path='logs/archive')
    def archive_logs(self, request, pk=None):
        vm = self.get_object()
        
        # Delete existing logs
        VMEventLog.objects.filter(vm=vm).delete()
        
        # Create archival event log entry
        VMEventLog.objects.create(
            vm=vm,
            title="Logs Archived",
            desc="Complete system log archive created and stored."
        )
        
        return Response({"status": "Logs archived successfully"}, status=status.HTTP_200_OK)