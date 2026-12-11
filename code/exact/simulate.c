/* Monte Carlo sanity check (NOT a proof): random markets with n firms, n+d workers.
   Firm-proposing deferred acceptance gives M0; all stable matchings are enumerated by
   breadth-first elimination of exposed rotations (successor-graph cycles). Prints one line
   per market: S D two_partner_firms [and for small n the ordered-pair class counts].
   Usage: simulate n d samples seed [classes]  */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static uint64_t st;
static uint64_t rnd(void){ st ^= st<<13; st ^= st>>7; st ^= st<<17; return st; }
static int n,d,m;
static int *fl;   /* fl[i*m+r] = r-th worker on firm i's list */
static int *fpos; /* fpos[i*m+j] = position of j on i's list */
static int *wr;   /* wr[j*n+i] = rank of firm i for worker j */
#define CAP 400000
static int *pool; static long np; static uint64_t *hkeys; static long *hidx; static long HS; static long *usedk; static long nused;
static uint64_t hashm(const int *M){ uint64_t h=1469598103934665603ULL; for(int i=0;i<n;i++){h^=(uint64_t)(M[i]+1); h*=1099511628211ULL;} return h; }
static long findins(const int *M,int insert){ uint64_t h=hashm(M); long k=h%HS; while(hidx[k]>=0){ if(hkeys[k]==h && !memcmp(pool+(size_t)hidx[k]*n,M,sizeof(int)*n)) return hidx[k]; k=(k+1)%HS;} if(!insert) return -1; if(np>=CAP) return -2; memcpy(pool+(size_t)np*n,M,sizeof(int)*n); hkeys[k]=h; hidx[k]=np; usedk[nused++]=k; return np++; }
int main(int argc,char**argv){
  n=atoi(argv[1]); d=atoi(argv[2]); long samples=atol(argv[3]); st=strtoull(argv[4],0,10)*2654435761ULL+12345; int classes=argc>5;
  m=n+d; fl=malloc(sizeof(int)*n*m); fpos=malloc(sizeof(int)*n*m); wr=malloc(sizeof(int)*m*n);
  pool=malloc(sizeof(int)*(size_t)CAP*n); HS=2*CAP+7; hkeys=malloc(sizeof(uint64_t)*HS); hidx=malloc(sizeof(long)*HS); usedk=malloc(sizeof(long)*CAP); nused=0; for(long k=0;k<HS;k++) hidx[k]=-1;
  int *M=malloc(sizeof(int)*n), *wf=malloc(sizeof(int)*m), *nxt=malloc(sizeof(int)*n), *succ=malloc(sizeof(int)*n), *col=malloc(sizeof(int)*n), *N2=malloc(sizeof(int)*n);
  int *best=malloc(sizeof(int)*n),*worst=malloc(sizeof(int)*n); int *tmp=malloc(sizeof(int)*m);
  for(long smp=0;smp<samples;smp++){
    for(int i=0;i<n;i++){ for(int j=0;j<m;j++) tmp[j]=j; for(int j=m-1;j>0;j--){int k=rnd()%(j+1); int t=tmp[j];tmp[j]=tmp[k];tmp[k]=t;} for(int r=0;r<m;r++){fl[i*m+r]=tmp[r]; fpos[i*m+tmp[r]]=r;} }
    for(int j=0;j<m;j++){ for(int i=0;i<n;i++) tmp[i]=i; for(int i=n-1;i>0;i--){int k=rnd()%(i+1); int t=tmp[i];tmp[i]=tmp[k];tmp[k]=t;} for(int r=0;r<n;r++) wr[j*n+tmp[r]]=r; }
    /* DA */
    for(int j=0;j<m;j++) wf[j]=-1; for(int i=0;i<n;i++) nxt[i]=0;
    int *stack=col; int sp=0; for(int i=0;i<n;i++) stack[sp++]=i;
    while(sp){ int i=stack[--sp]; int j=fl[i*m+nxt[i]++]; if(wf[j]<0){wf[j]=i; M[i]=j;} else if(wr[j*n+i]<wr[j*n+wf[j]]){ int o=wf[j]; wf[j]=i; M[i]=j; stack[sp++]=o; } else stack[sp++]=i; }
    for(long k=0;k<nused;k++) hidx[usedk[k]]=-1; nused=0; np=0; findins(M,1);
    int overflow=0;
    for(long q=0;q<np;q++){
      int *C=pool+(size_t)q*n; for(int j=0;j<m;j++) wf[j]=-1; for(int i=0;i<n;i++) wf[C[i]]=i;
      for(int i=0;i<n;i++){ succ[i]=-1; N2[i]=-1; for(int r=fpos[i*m+C[i]]+1;r<m;r++){ int j=fl[i*m+r]; if(wf[j]<0){ break; } if(wr[j*n+i]<wr[j*n+wf[j]]){ succ[i]=wf[j]; N2[i]=j; break; } } }
      for(int i=0;i<n;i++) col[i]=0;
      for(int i=0;i<n;i++){ if(col[i]) continue; int x=i; while(x>=0 && col[x]==0){ col[x]=i+1; x=succ[x]; }
        if(x>=0 && col[x]==i+1){ /* cycle through x */ int *Mn=tmp; memcpy(Mn,C,sizeof(int)*n); int y=x; do{ Mn[y]=N2[y]; y=succ[y]; }while(y!=x);
          if(findins(Mn,1)==-2){overflow=1;} C=pool+(size_t)q*n; }
        for(int y=i; y>=0 && col[y]==i+1; y=succ[y]) { col[y]=-1; if(y==x) break; } }
      if(overflow) break; }
    long S=np; int D=0, twop=0;
    for(int i=0;i<n;i++){ best[i]=m; worst[i]=-1; }
    for(long q=0;q<np;q++){ int *C=pool+(size_t)q*n; for(int i=0;i<n;i++){ int r=fpos[i*m+C[i]]; if(r<best[i])best[i]=r; if(r>worst[i])worst[i]=r; } }
    for(int i=0;i<n;i++) if(best[i]!=worst[i]) D++;
    /* firms with exactly two distinct stable partners */
    if(np<=20000){ for(int i=0;i<n;i++){ if(best[i]==worst[i]) continue; int a=-1,b=-1,more=0; for(long q=0;q<np;q++){int w=pool[(size_t)q*n+i]; if(w==a||w==b) continue; if(a<0)a=w; else if(b<0)b=w; else {more=1;break;}} if(!more) twop++; } } else twop=-1;
    printf("%ld %d %d%s", S, D, twop, overflow?" OVF":"");
    if(classes){ static long T[16][16]; memset(T,0,sizeof T); for(long p=0;p<np;p++) for(long q=0;q<np;q++){int a=0,b=0; for(int i=0;i<n;i++){int r1=fpos[i*m+pool[(size_t)p*n+i]], r2=fpos[i*m+pool[(size_t)q*n+i]]; if(r1<r2)a++; else if(r2<r1)b++;} if(a<16&&b<16) T[a][b]++;} for(int a=0;a<16;a++) for(int b=0;b<16;b++) if(T[a][b]) printf(" %d,%d:%ld",a,b,T[a][b]); }
    printf("\n"); }
  return 0; }
