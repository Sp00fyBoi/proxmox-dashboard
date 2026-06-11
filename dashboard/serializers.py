from rest_framework import serializers

class VMSerializer(serializers.Serializer):
    vmid = serializers.IntegerField()
    name = serializers.CharField()
    status = serializers.CharField()
    node = serializers.CharField()
    memory = serializers.IntegerField(required=False)
    cores = serializers.IntegerField(required=False)