import boto3
from json import dumps

class SNSService:
    sns_client=None
    def __init__(self,ACCESS_KEY_ID,ACCESS_KEY,REGION,TOPIC_ARN):
        try:
            if(SNSService.sns_client is None):
                SNSService.sns_client=boto3.client(service_name='sns',region_name=REGION,aws_access_key_id=ACCESS_KEY_ID,aws_secret_access_key=ACCESS_KEY)
            self.topic_arn=TOPIC_ARN
        except Exception:
            raise ValueError("ERROR WHILE CONNECTING TO AWS SNS SERVICE")
    
    
    def trigger_alert(self,device_id,time_stamp,reference_id):
        payload=self.__send_emergency_alert(device_id,time_stamp)
        self.__publish_message(payload)
    
    def __send_emergency_alert(self,device_id,time_stamp):
        payload={"severity":"CRITICAL PLEASE CONTACT DOCTOR","device_id":device_id,"DateTime":time_stamp}
        return dumps(payload)
    
    def __publish_message(self,message):
        """ Helper: The final push to the AWS Cloud. """
        try:
            SNSService.sns_client.publish(TopicArn=self.topic_arn,Message=message)
        except Exception as e:
            raise AlertDispatcher(f"DISPATCH FAILURE: AWS rejected the alert: {e}")
        
class AlertDispatcher(Exception):
    pass