"""R5900 decoder for dialogue only. Negative offsets use the scene. Positive values select checked font padding."""
import struct
def hook(elf):
    data=bytearray(elf)
    pc=0x5c6988
    # Extend file-backed data up to, but excluding, .sbss. Memory size unchanged.
    assert struct.unpack_from('<I',elf,132)[0]==0x402888
    assert elf[0x4c7988:0x4c7a00]==bytes(120)
    struct.pack_into('<I',data,132,0x402900)
    for call,owner in [(0x14ae48,17),(0x14b7b0,17),(0x17dc38,16)]:
        pos=call-0xff000
        assert struct.unpack_from('<II',elf,pos)==(0x0c000000+0x14ac50//4,0xac040374+(owner<<21))
        struct.pack_into('<II',data,pos,0x0c000000+pc//4,0x24070374+(owner<<21))
    code=[
        0x8c820000, # lw v0,0(a0)
        0x24430001, # addiu v1,v0,1
        0x04600003, # bltz v1,packed
        0x8c880004, # lw t0,4(a0)
        0x08000000+0x14ac50//4, # stock count
        0xace40000, # sw a0,0(a3)
        0x78890010, # lq t1,16(a0)
        0x788a0020, # lq t2,32(a0)
        0x788b0030, # lq t3,48(a0)
        0xdc8e0008, # ld t6,8(a0) second vertex delta
        0x05020001, # bltzl t0, +1 (delay slot only for relative addresses)
        0x00884023, # subu t0,a0,t0
        0xace80000, # sw t0,0(a3)
        0xdc8c0040, # loop: ld t4,64(a0)
        0xdc8d0048, # ld t5,72(a0)
        0xfd0c0000,0xfd000008, # sd t4,0(t0) / sd zero,8(t0)
        0x7d090010,0x7d0a0020, # sq t1,16(t0) / sq t2,32(t0)
        0x7d0b0030,0x7d0b0040, # sq t3,48(t0) / sq t3,64(t0)
        0xfd0d0030, # sd t5,48(t0)
        0x01ae682d, # daddu t5,t5,t6
        0xfd0d0040, # sd t5,64(t0)
        0x24840010, # addiu a0,a0,16
        0x24420001, # addiu v0,v0,1 (includes sentinel)
        0x1440fff2, # bnez v0,loop
        0x25080050, # addiu t0,t0,80
        0x03e00008,0x00031023 # jr ra / subu v0,zero,v1
    ]
    struct.pack_into('<30I',data,0x4c7988,*code)
    return bytes(data)

def pack(raw,delta):
    count=len(raw)//80
    data=struct.pack('<iiII',-count-1,delta,288,144)+raw[16:48]+struct.pack('<4I',0,0,0,1)
    for i in range(0,count*80,80):
        data+=raw[i:i+8]+raw[i+48:i+56]
    return data+raw[-16:]
