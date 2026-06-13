from rest_framework import serializers
from django.utils import timezone
from .models import VirtualMachine, VMEventLog

class VMEventLogSerializer(serializers.ModelSerializer):
    time = serializers.SerializerMethodField()

    class Meta:
        model = VMEventLog
        fields = ['time', 'title', 'desc']

    def get_time(self, obj):
        now = timezone.now()
        diff = now - obj.timestamp
        if diff.days == 0:
            return obj.timestamp.strftime("%I:%M %p")
        elif diff.days == 1:
            return "Yesterday"
        else:
            return f"{diff.days} days ago"

class VirtualMachineSerializer(serializers.ModelSerializer):
    cpu = serializers.SerializerMethodField()
    memory = serializers.SerializerMethodField()
    disk = serializers.SerializerMethodField()
    cpuUsage = serializers.SerializerMethodField()
    memoryAllocated = serializers.CharField(source='memory_allocated', read_only=True)
    networkOut = serializers.SerializerMethodField()
    totalTransfer = serializers.CharField(source='total_transfer', read_only=True)
    cpuHistory = serializers.ListField(child=serializers.IntegerField(), source='cpu_history', read_only=True)
    provisioned = serializers.SerializerMethodField()
    logs = VMEventLogSerializer(many=True, read_only=True)

    class Meta:
        model = VirtualMachine
        fields = [
            'id', 'name', 'status', 'cpu', 'memory', 'disk', 
            'node', 'ip', 'os', 'provisioned', 'cpuUsage', 
            'memoryAllocated', 'networkOut', 'totalTransfer', 
            'cpuHistory', 'logs'
        ]

    def get_cpu(self, obj):
        return f"{obj.cpu} vCPU"

    def get_memory(self, obj):
        return f"{obj.memory} GB"

    def get_disk(self, obj):
        return f"{obj.disk} GB"

    def get_cpuUsage(self, obj):
        return f"{obj.cpu_usage}%"

    def get_networkOut(self, obj):
        return f"{obj.network_out} MB/s"

    def get_provisioned(self, obj):
        diff = timezone.now() - obj.provisioned
        if diff.days == 0:
            return "Just now"
        elif diff.days == 1:
            return "Yesterday"
        else:
            return f"{diff.days} days ago"

class VirtualMachineCreateSerializer(serializers.ModelSerializer):
    os = serializers.ChoiceField(choices=[('ubuntu-22', 'ubuntu-22'), ('debian-11', 'debian-11'), ('centos-9', 'centos-9')])
    raw_id = serializers.CharField(source='id')

    class Meta:
        model = VirtualMachine
        fields = ['raw_id', 'name', 'cpu', 'memory', 'disk', 'os']

    def validate_raw_id(self, value):
        formatted_id = value if value.startswith("vm-") else f"vm-{value}"
        if VirtualMachine.objects.filter(id=formatted_id).exists():
            raise serializers.ValidationError("This VM ID is already in use.")
        return formatted_id

    def create(self, validated_data):
        import random
        vm_id = validated_data.get('id')
        name = validated_data.get('name')
        cpu = validated_data.get('cpu')
        memory = validated_data.get('memory')
        disk = validated_data.get('disk')
        os_choice = validated_data.get('os')

        # Map Form OS choice to long format representation
        os_map = {
            'ubuntu-22': 'Ubuntu 22.04 LTS',
            'debian-11': 'Debian 11',
            'centos-9': 'CentOS Stream 9'
        }
        os_name = os_map.get(os_choice, 'Ubuntu 22.04 LTS')

        # Determine Node based on VM ID digit configuration
        try:
            numeric_id = int(''.join(filter(str.isdigit, vm_id)))
        except ValueError:
            numeric_id = random.randint(1, 100)

        node = "us-east-1a-node-04" if numeric_id % 2 == 0 else "us-west-2a-node-01"
        ip = f"10.0.{random.randint(2, 13)}.{random.randint(1, 254)}"

        # Default telemetry values
        cpu_usage = 15.0
        memory_allocated = round(memory * 0.2, 1)
        network_out = 0.1
        total_transfer = "0 GB"
        cpu_history = [0, 0, 0, 0, 5, 10, 15, 15]

        # Save VM instance
        vm = VirtualMachine.objects.create(
            id=vm_id,
            name=name,
            status='Running',
            cpu=cpu,
            memory=memory,
            disk=disk,
            node=node,
            ip=ip,
            os=os_name,
            cpu_usage=cpu_usage,
            memory_allocated=memory_allocated,
            network_out=network_out,
            total_transfer=total_transfer,
            cpu_history=cpu_history
        )

        # Append initial VM events record
        VMEventLog.objects.create(
            vm=vm,
            title="Instance Provisioned",
            desc="VM deployment completed successfully."
        )

        return vm