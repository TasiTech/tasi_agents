import os
import sys

sys.path.append(os.path.dirname(__file__))
sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), ".."))
from src.common.constants import AppType
from src.common.messages import AppRequestMessage, ChunkMessage, AppResponseMessage
from interactive_app import InteractiveApp
from bi_streaming_app import BiStreamingApp


class AppFactory(object):
    AppDict = {
        AppType.APP_TYPE_INTERACTIVE.value: InteractiveApp,
        AppType.APP_TYPE_BI_STREAMING.value: BiStreamingApp,
    }

    @classmethod
    def load_app(cls, app_type, req:AppRequestMessage = None):
        return cls.AppDict[app_type](rep=req)
