import time
from datetime import datetime
import threading

# 1.模型类
class AIModel:  # 父类
    def __init__(self,name,model_type):
        self.name = name
        self.model_type = model_type

    def predict(self,input_data):
        raise NotImplementedError("子类必须实现predict方法")  
    
class TextModel(AIModel):
    def predict(self, input_data):  # 重写
        print(f"{self.name}正在生成文字：{input_data}")
        time.sleep(1)               # 推理休眠1s
        return f"文本结果：{input_data}"
    
class ImageModel(AIModel):
    def predict(self, input_data):  # 重写
        print(f"{self.name}正在识别图像：{input_data}")
        time.sleep(2)               # 休眠2s
        return f"图像结果：{input_data}"
        
class AudioModel(AIModel):
    def predict(self, input_data):  # 重写
        print(f"{self.name}正在语音播报：{input_data}")
        time.sleep(3)               # 休眠3s
        return f"语音播报结果：{input_data}"
    
# 2.调度器
class Scheduler:
    lock = threading.Lock() # 锁（类属性）
    records = []            # 任务记录表

     # 保护方法  约定:仅限本类、子类内部使用,外部不建议调用,语法不强制拦截
    def _run_one(self,user_name,model,input_data):    # model 是一个对象
        '''
        执行单任务，加锁写进记录
        '''
        start = datetime.now()             # 任务开始时间戳
        result = model.predict(input_data) # 执行任务
        end = datetime.now()               # 任务结束时间戳
        cost = (end - start).total_seconds()    

        Scheduler.lock.acquire() # 上锁   ==使用类属性：类名.类属性名==
        Scheduler.records.append({
            "user":user_name,
            "model":model.name,
            "cost":cost,
            "result":result
        })
        Scheduler.lock.release() # 解锁




    def run_serial(self,tasks):  # tasks 用户任务列表(即：参数列表)
        '''
        串行依次执行所有任务
        '''
        for i in tasks:         # i 是列表 列表有序不可变
           self._run_one(i[0],i[1],i[2])

    def run_concurrent(self,tasks):
        '''
        多线程并发执行
        '''
        threads = [] # 线程列表
        for i in tasks:  # 把用户列表中的每一个任务装载到线程列表中
            t = threading.Thread(target= self._run_one,args=(i[0],i[1],i[2]))
            threads.append(t) 

        for t in threads:   # 启动线程
            t.start()  

        for t in threads:   # 等待所有线程结束
            t.join()

    def report(self):
        '''
        格式化打印每条任务情况
        '''
        print("\n=========请求明细=========")
        for r in Scheduler.records:
            print(f"{r['user']}->{r['model']},耗时[{r['cost']:.2f}]秒，结果：[{r['result']}]")

# 主函数
def main():
    x = Scheduler()

    text_model = TextModel("GPT小助手","文本生成")
    image_model = ImageModel("图片识别器","图片生成")
    audio_model = AudioModel("语音播报器","语音播报")

    # 用户任务列表
    tasks = [
        ["用户A", text_model,"写首诗"],
        [ "用户B", image_model,"cat.jpg"],
        ["用户C", text_model,"讲个笑话"],
        ["用户D", audio_model,"啦啦啦—~"],
        [ "用户E", image_model,"dog.jpg"],
        ["用户F", audio_model,"呱呱呱~"],        
        ]

    # 串行执行
    print("========串行========\n")
    
    serial_total_start = datetime.now()
    x.run_serial(tasks)
    serial_total_end = datetime.now()

    serial_total = (serial_total_end - serial_total_start).total_seconds()

    # 并行执行
    print("\n========并行========\n")
    
    concurrent_total_start = datetime.now()
    x.run_concurrent(tasks)
    concurrent_total_end = datetime.now()

    concurrent_total = (concurrent_total_end - concurrent_total_start).total_seconds()
    
    report_text = f'''\n
    【串行运行总耗时】：{serial_total:.2f}
    【并行运行总耗时】：{concurrent_total:.2f}
    【并行比串行节省时长】:{serial_total-concurrent_total:.2f}
    【加速比】：{serial_total/concurrent_total:.2f}
    【当前系统时间】：{datetime.now()}\n'''
    
    with open("D:/AI课程/7.15/reporte.txt","a",encoding="utf-8") as f:  # w写入或重写，a追加，r读取
        f.write(report_text)

    print(report_text)
    
# 程序入口：
if __name__ == "__main__":
    main()
