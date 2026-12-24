"""Mise en forme des noms publiés en capitales par RTE."""
import re
petits={'de','du','des','la','le','les','sur','sous','en','et','au','aux','à','a','lès'}
def titre(s):
    s=re.sub(r'\bSTE?(?=[- ])',lambda m:'SAINTE' if m[0]=='STE' else 'SAINT',s).replace(' - ','-')
    s=re.sub(r"\b([LD]) ",r"\1'",s.strip())
    w=[x if i and x in petits else re.sub(r"(^|[-'(])(\w)",lambda m:m[1]+m[2].upper(),x) for i,x in enumerate(s.lower().split())]
    return re.sub(r"-(De|Du|Des|La|Le|Les|Sur|Sous|En|Et|Au|Aux)-",lambda m:m[0].lower(),re.sub(r"\b([LD])'",lambda m:m[1].lower()+"'",' '.join(w)))
def article(s):
    """« TALUS (LES) » devient « LES TALUS »."""
    return re.sub(r"^(.+?) ?\((LE|LA|LES|L ?'?)\)(.*)$",lambda k:(k[2].strip(" '")+("'" if k[2][0]=='L' and len(k[2].strip(" '"))==1 else ' ')+k[1]+k[3]),s)
