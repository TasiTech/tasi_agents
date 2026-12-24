from pydantic import BaseModel
from typing import Optional, Dict, List, Union

class BaseAppConfig(BaseModel):
    app_id: str
    app_name: str
    app_type: str
    agent_name: str



class BiStreamingAppConfig(BaseAppConfig):
    pass
   

class InteractiveAppConfig(BaseAppConfig):
    pass

