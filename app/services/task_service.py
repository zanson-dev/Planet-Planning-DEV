from dao.gantt_task_dao import GanttTaskDAO

class Task_Service:
    
    def __init__(self, db):
        self.db = db
        self.dao = GanttTaskDAO(db)

    def update_sort_order(self, orderId):
        
        try:
            self.dao.update_sort_order(orderId)
        except ValueError:
            return None
        
        return self.dao