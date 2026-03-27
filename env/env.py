import gym
import copy
from env.utils.instance import JSP_Instance
from env.utils.mach_job_op import *
from env.utils.graph import Graph

class JSP_Env(gym.Env):
    def __init__(self, args):
        self.args = args
        self.jsp_instance = JSP_Instance(args)

    def step(self, step_op):
        current_makespan = self.get_makespan()
        self.jsp_instance.assign(step_op)
        avai_ops = self.get_filtered_avai_ops()
        next_makespan = self.get_makespan()
        return avai_ops, current_makespan - next_makespan, self.done()
    
    def reset(self):
        self.jsp_instance.reset()
        return self.get_filtered_avai_ops()
       
    def done(self):
        return self.jsp_instance.done()

    def get_makespan(self):
        return max(m.avai_time() for m in self.jsp_instance.machines)    

    def get_graph_data(self):
        return self.jsp_instance.get_graph_data()
        
    def load_instance(self, filename):
        self.jsp_instance.load_instance(filename)
        return self.get_filtered_avai_ops()
    
    def get_filtered_avai_ops(self):
        """
        获取可用操作，并根据DPW进行过滤
        """
        avai_ops = self.jsp_instance.current_avai_ops()
        
        # 如果启用了DPW且有可用操作
        if self.args.use_dpw and avai_ops:
            # 获取动态优先级窗口
            priority_job_ids = self.jsp_instance.get_dynamic_priority_window(self.args.dpw_window_size)
            
            # 过滤操作，只保留窗口内工件的操作
            if priority_job_ids:
                filtered_ops = [op for op in avai_ops if op['job_id'] in priority_job_ids]
                # 如果过滤后没有操作，回退到原始操作列表
                if filtered_ops:
                    avai_ops = filtered_ops
        
        return avai_ops
    