/* Exhaustive exact enumeration of random stable matching markets.
   n firms, n+d workers, complete strict uniform lists.
   Firm 0's list is fixed to the identity by relabelling workers (multiply counts by 1).
   Output: histogram of S, of V (# firms with >1 stable partner), ordered-pair class counts T(a,b),
   power sums of S, and checks of structural facts. All integer counts. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXN 4
#define MAXW 6
static int n,d,m;
static int perms_w[720][MAXW]; static int npw;   /* perms of m workers */
static int perms_f[24][MAXN]; static int npf;    /* perms of n firms */
static int fr[MAXN][MAXW];  /* fr[i][j]=rank of worker j for firm i (0 best) */
static int wr[MAXW][MAXN];  /* wr[j][i]=rank of firm i for worker j */
static int inj[720][MAXN]; static int ninj;
static long long histS[1000], histV[64], T[8][8], sumS[6];
static long long pcount=0, viol=0;
static void genperms(int k,int *a,int len,int used,int (*out)[MAXW],int *cnt,int width){
  if(len==k){ memcpy(out[*cnt],a,sizeof(int)*width); (*cnt)++; return;}
  for(int x=0;x<k;x++) if(!(used>>x&1)){a[len]=x;genperms(k,a,len+1,used|1<<x,out,cnt,width);} }
static void geninj(int len,int *a,int used){
  if(len==n){ memcpy(inj[ninj++],a,sizeof(int)*n); return;}
  for(int x=0;x<m;x++) if(!(used>>x&1)){a[len]=x;geninj(len+1,a,used|1<<x);} }
static int stable(int *M){
  int wf[MAXW]; for(int j=0;j<m;j++) wf[j]=-1; for(int i=0;i<n;i++) wf[M[i]]=i;
  for(int i=0;i<n;i++) for(int j=0;j<m;j++){ if(fr[i][j]<fr[i][M[i]]){ if(wf[j]<0) return 0; if(wr[j][i]<wr[j][wf[j]]) return 0; } }
  return 1; }
static int pf[24][MAXN];
static void process(void){
  int st[720], ns=0;
  for(int k=0;k<ninj;k++) if(stable(inj[k])) st[ns++]=k;
  pcount++; histS[ns]++;
  long long p=1; for(int r=1;r<=5;r++){p*=ns; sumS[r]+=p;}
  /* firm-optimal and worker-optimal */
  int best[MAXN],worst[MAXN];
  for(int i=0;i<n;i++){best[i]=99;worst[i]=-1; for(int s=0;s<ns;s++){int r=fr[i][inj[st[s]][i]]; if(r<best[i])best[i]=r; if(r>worst[i])worst[i]=r;}}
  int V=0; for(int i=0;i<n;i++) if(best[i]!=worst[i]) V++;
  histV[V]++;
  /* check best assignment is a stable matching (firm-optimal exists) */
  { int ok=0; for(int s=0;s<ns;s++){int e=1; for(int i=0;i<n;i++) if(fr[i][inj[st[s]][i]]!=best[i]) e=0; if(e) ok=1;} if(!ok) viol++; }
  /* same unmatched workers in all stable matchings */
  for(int s=0;s<ns;s++){ int used=0,u0=0; for(int i=0;i<n;i++){used|=1<<inj[st[s]][i]; u0|=1<<inj[st[0]][i];} if(used!=u0) viol++; }
  for(int s=0;s<ns;s++) for(int t=0;t<ns;t++){
    int a=0,b=0; for(int i=0;i<n;i++){int r1=fr[i][inj[st[s]][i]], r2=fr[i][inj[st[t]][i]]; if(r1<r2)a++; else if(r2<r1)b++;}
    T[a][b]++; }
}
int main(int argc,char**argv){
  n=atoi(argv[1]); d=atoi(argv[2]); m=n+d;
  int a[MAXW]; genperms(m,a,0,0,perms_w,&npw,MAXW);
  { int cnt=0; static int tmp[24][MAXW]; genperms(n,a,0,0,tmp,&cnt,MAXW); npf=cnt; for(int k=0;k<cnt;k++) for(int i=0;i<n;i++) pf[k][i]=tmp[k][i]; }
  int b[MAXN]; geninj(0,b,0);
  /* firm 0 list = identity order */
  for(int j=0;j<m;j++) fr[0][j]=j;
  long long tot_f=1; for(int i=1;i<n;i++) tot_f*=npw;
  long long tot_w=1; for(int j=0;j<m;j++) tot_w*=npf;
  for(long long cf=0;cf<tot_f;cf++){
    long long c=cf; for(int i=1;i<n;i++){ int *P=perms_w[c%npw]; c/=npw; for(int r=0;r<m;r++) fr[i][P[r]]=r; }
    for(long long cw=0;cw<tot_w;cw++){
      long long c2=cw; for(int j=0;j<m;j++){ int *Q=pf[c2%npf]; c2/=npf; for(int r=0;r<n;r++) wr[j][Q[r]]=r; }
      process(); } }
  printf("{\"n\":%d,\"d\":%d,\"profiles\":%lld,\"violations\":%lld,\n \"histS\":{",n,d,pcount,viol);
  int f=1; for(int s=0;s<1000;s++) if(histS[s]){printf("%s\"%d\":%lld",f?"":",",s,histS[s]);f=0;}
  printf("},\n \"histV\":{"); f=1; for(int s=0;s<64;s++) if(histV[s]){printf("%s\"%d\":%lld",f?"":",",s,histV[s]);f=0;}
  printf("},\n \"powersums\":["); for(int r=1;r<=5;r++) printf("%s%lld",r>1?",":"",sumS[r]);
  printf("],\n \"T\":{"); f=1; for(int x=0;x<8;x++) for(int y=0;y<8;y++) if(T[x][y]){printf("%s\"%d,%d\":%lld",f?"":",",x,y,T[x][y]);f=0;}
  printf("}}\n"); return 0; }
