import sys; from PIL import Image
o,c,w,*n=sys.argv[1:]; c=int(c); w=int(w); S='shots/'; im=[Image.open(S+x+'.png').convert('RGB') for x in n]; h=w*9//16
s=Image.new('RGB',(c*w,((len(n)+c-1)//c)*h)); [s.paste(i.resize((w,h),Image.LANCZOS),(k%c*w,k//c*h)) for k,i in enumerate(im)]; s.save(S+o+'.png')
