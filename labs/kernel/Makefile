KDIR ?= /usr/src/linux-headers-6.12.107+deb13-amd64
PWD := $(shell pwd)
obj-m := hola.o

all:
	$(MAKE) -C $(KDIR) M=$(PWD) modules

clean:
	$(MAKE) -C $(KDIR) M=$(PWD) clean
