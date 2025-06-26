# 导入A2A SDK核心组件
# AgentExecutor：执行器抽象类，必须实现execute和cancel方法
# RequestContext：请求上下文，包含任务ID、上下文ID等信息
from a2a.server.agent_execution import AgentExecutor, RequestContext
# EventQueue：事件队列，用于向客户端发送消息/事件
from a2a.server.events import EventQueue
# 工具函数：创建一个Agent发送的文本消息
from a2a.utils import new_agent_text_message


# --8<-- [start:HelloWorldAgent]
class HelloWorldAgent:
    """
    简单的Hello World智能体实现
    
    这是一个基础智能体，不依赖任何特定框架（文档中提到可以用LangGraph等框架实现）
    仅实现了一个invoke方法，返回固定的"Hello World"字符串
    """

    async def invoke(self) -> str:
        return 'Hello World'


# --8<-- [end:HelloWorldAgent]


# --8<-- [start:HelloWorldAgentExecutor_init]
class HelloWorldAgentExecutor(AgentExecutor):
    """
    Hello World智能体的执行器
    
    继承自AgentExecutor抽象类，必须实现execute和cancel接口
    负责接收任务请求，并调用Agent生成响应（文档1.基本构成中的AgentExecutor定义）
    """

    def __init__(self):
        self.agent = HelloWorldAgent()

    # --8<-- [end:HelloWorldAgentExecutor_init]
    # --8<-- [start:HelloWorldAgentExecutor_execute]
    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        """
        执行任务的核心方法（必须实现的接口）
        
        参数：
            context: RequestContext - 包含任务上下文信息（如task_id, context_id等）
            event_queue: EventQueue - 事件队列，用于将结果发送给客户端
        
        流程：
            1. 调用智能体的invoke方法获取结果
            2. 将结果封装为Agent消息并加入事件队列
            （消息会被A2A服务器处理并发送给客户端）
        """
        result = await self.agent.invoke()
        await event_queue.enqueue_event(new_agent_text_message(result))

    # --8<-- [end:HelloWorldAgentExecutor_execute]

    # --8<-- [start:HelloWorldAgentExecutor_cancel]
    async def cancel(
        self, context: RequestContext, event_queue: EventQueue
    ) -> None:
        """
        取消任务的方法（必须实现的接口）
        
        本示例不支持取消操作，直接抛出异常
        
        参数：
            context: RequestContext - 任务上下文信息
            event_queue: EventQueue - 事件队列
        """
        raise Exception('cancel not supported')

    # --8<-- [end:HelloWorldAgentExecutor_cancel]
