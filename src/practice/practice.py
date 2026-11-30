
from dataclasses import dataclass, replace

@dataclass(frozen=True)
class OrderItem:
    name:str
    price:float
    tags:tuple[str,...]=()

    def add_tag(self,tag:str)->OrderItem:
        return replace(self,tags=self.tags + (tag,))


item1=OrderItem(name='TV',price=1000.0,tags=('electronics',))

item2=item1.add_tag(('bag'))

print(item1.tags)
print(item2.tags)