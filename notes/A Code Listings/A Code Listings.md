---
tags: ["thesis/chapter"]
chapter: "A"
aliases: ["Appendix A"]
---

# Appendix A: Code Listings

This appendix provides the source code developed and utilized throughout this study. It contains the `FreeFem++` implementation scripts, algorithms, and functions referenced in the main text, ensuring complete reproducibility of the computational results and numerical experiments.

Listing [[#^lst-batchelor-block|A.1]] details the source code utilized to compute the numerical solutions for the Batchelor cornerflow problem. The script implements a block matrix variational formulation to solve the steady-state Stokes equations, enforcing analytical stream functions as boundary conditions to evaluate domain kinematics. Additionally, the code includes routines for error analysis and data exportation for external visualization.

**Listing A.1:** Batchelor's Cornerflow Problem - Block VARF Formulation ^lst-batchelor-block

```cpp
load "iovtk"

int n = 10;
mesh Th = square(n, n, [x, y]); 
real U = 1.0;

fespace Sh(Th, P2);
Sh psi;
real C = (1.0/(0.25*pi^2 - 1.0)); 

psi = C*(x^2 + y^2)^0.5*U*(
         0.25* pi^2*sin(atan2(y, x)) 
         - 0.5*pi*atan2(y,x)*sin(atan2(y, x)) 
         - atan2(y, x)*cos(atan2(y, x))
      );

Sh vvx = dy(psi);    
Sh vvy = -dx(psi); 

fespace Vh(Th, [P2, P2]); 
fespace Ph(Th, P1);

varf vK([vx, vy], [wx, wy]) 
    = int2d(Th)(
          dx(wx)*dx(vx) + dy(wy)*dy(vy)
        + ((dy(wx) + dx(wy))*(dy(vx) + dx(vy)))/2
    )
    + on(4, vx=0, vy=0)            
    + on(1, vx=U, vy=0)            
    + on(2, vx=vvx, vy=vvy)        
    + on(3, vx=vvx, vy=vvy);       

varf vG([p], [wx, wy])
    = int2d(Th)( -p * (dx(wx) + dy(wy)) 
);

varf vD([vx, vy], [q])
    = int2d(Th)( -q * (dx(vx) + dy(vy)) );

real epsP = 1e-10;
varf vM([p], [q])
    = int2d(Th)( 
        epsP * p * q 
);

matrix K  = vK(Vh, Vh);   
matrix G  = vG(Ph, Vh);   
matrix D  = vD(Vh, Ph);   
matrix M  = vM(Ph, Ph);   

real[int] rhsV = vK(0, Vh);
real[int] rhsP(Ph.ndof); 
rhsP = 0; 

matrix S = [ [K, G],
             [D, M] ];

real[int] F = [rhsV, rhsP];

set(S, solver=sparsesolver); 
real[int] sol = S^-1 * F;

Vh [u, v];
Ph p;

int sizeV = Vh.ndof;
int sizeP = Ph.ndof;

u[] = sol(0 : sizeV-1);
p[] = sol(sizeV : sizeV+sizeP-1);

plot([u, v], coef=0.1, cmm="Numeric Solution (Block Solver)", nbiso=20, wait=true, value=true);
plot(p, cmm="Numeric Pressure", fill=true, nbiso=20, wait=true);
plot([vvx, vvy], coef=0.1, psi, value=true, cmm="Analytic Velocity / Streamlines", wait=true);

Sh errU = sqrt((u - vvx)^2 + (v - vvy)^2);
real L2error = sqrt(int2d(Th)(errU^2));
cout << "L2 Error Norm = " << L2error << endl;

int[int] Order = [1]; 

savevtk("Batchelor_Cornerflow.vtu", Th, [u, v, 0], p, [vvx, vvy, 0], errU, 
        dataname="Velocity Pressure Analytic_Velocity Velocity_Error", order=Order);
```

**Listing A.2:** Batchelor's Cornerflow Problem - 3D ^lst-batchelor-3d

```cpp
load "msh3"
load "iovtk"

real alpha = pi/4;       
real U = -1.0;           
real L = 1.0;            
real H = L * tan(alpha); 
real Zmax = 0.5;         

border Hypotenuse(t=0, L){x=t; y=H*(1 - t/L); label=3;} 
border Right(t=0, H){x=L; y=t; label=2;}                
border Top(t=L, 0){x=t; y=H; label=1;}                  

int n = 15;  
int nz = 5;  

mesh Th2 = buildmesh(Hypotenuse(n) + Right(n) + Top(n));

int[int] rMid = [1, 1, 2, 2, 3, 3]; 
int[int] rUp = [0, 4];   
int[int] rDown = [0, 5]; 

mesh3 Th = buildlayers(Th2, nz, zbound=[0., Zmax], labelmid=rMid, labelup=rUp, labeldown=rDown);

fespace Vh(Th, P2);
fespace Ph(Th, P1);

Vh u, v, w;
Vh uu, vv, ww;
Ph p, pp;

func real r(real x, real y) { 
    return sqrt(x^2 + (y - H)^2); 
}

func real theta(real x, real y) { 
    return atan2(H-y, x); 
}

real denom = alpha^2 - sin(alpha)^2;

macro psi(r, th) ( (r*U/denom) * (alpha*(alpha-th)*sin(th) - th*sin(alpha)*sin(alpha-th)) ) //
macro dfdth(th) ( alpha*( -sin(th) + (alpha-th)*cos(th) ) - sin(alpha)*( sin(alpha-th) - th*cos(alpha-th) ) ) //
macro vr(r, th) ( (U/denom) * dfdth(th) ) //
macro vth(r, th) ( -(U/denom) * (alpha*(alpha-th)*sin(th) - th*sin(alpha)*sin(alpha-th)) ) // 

func real exactU(real x, real y) {
    real rr = r(x,y);
    if(rr < 1e-6) return U; 
    real th = theta(x,y);
    return vr(rr, th) * (x/rr) + vth(rr, th) * ((y-H)/rr);
}

func real exactV(real x, real y) {
    real rr = r(x,y);
    if(rr < 1e-6) return 0;
    real th = theta(x,y);
    return vr(rr, th) * ((y-H)/rr) + vth(rr, th) * (-x/rr);
}

problem Stokes3D([u, v, w, p], [uu, vv, ww, pp])
    = int3d(Th)(
          dx(u)*dx(uu) + dy(u)*dy(uu) + dz(u)*dz(uu)
        + dx(v)*dx(vv) + dy(v)*dy(vv) + dz(v)*dz(vv)
        + dx(w)*dx(ww) + dy(w)*dy(ww) + dz(w)*dz(ww)
        - p * (dx(uu) + dy(vv) + dz(ww))
        - pp * (dx(u) + dy(v) + dz(w))
        - 1e-8 * p * pp 
    )
    + on(1, 2, 3, 4, 5, u=exactU(x,y), v=exactV(x,y), w=0);

Stokes3D;

real L2normAnalytic = sqrt( int3d(Th)( exactU(x,y)^2 + exactV(x,y)^2 ) );
real L2errorV = sqrt( int3d(Th)( (u - exactU(x,y))^2 + (v - exactV(x,y))^2 + w^2 ) );
real RelL2errorV = L2errorV / L2normAnalytic;

cout << "==========================================" << endl;
cout << " 3D ERROR ANALYSIS" << endl;
cout << "==========================================" << endl;
cout << " Wedge Angle (alpha) : " << alpha << " radians" << endl;
cout << " Degrees of Freedom  : " << Vh.ndof * 3 + Ph.ndof << endl;
cout << " Absolute L2 Error   : " << L2errorV << endl;
cout << " Relative L2 Error   : " << RelL2errorV << endl;
cout << "==========================================" << endl;
```

**Listing A.3:** Batchelor's Cornerflow Problem - 3D Angled Slab ^lst-batchelor-3dangled

```cpp
load "msh3"
load "iovtk"

real H = 1.0;          
real Ltop = 1.0;       
real Lbottom = 2.0;    
real Zmax = 1.0;       

border BottomOutlet(t=0, Lbottom){ x=t; y=0; label=1; }
border RightWall(t=0, 1){                               
    x = Lbottom + t*(Ltop - Lbottom); 
    y = t*H; 
    label=2; 
}
border TopWall(t=0, Ltop){ x=Ltop-t; y=H; label=3; }    
border Inlet(t=0, H){ x=0; y=H-t; label=4; }            

int n = 10; 
int nz = 10;
mesh Th2 = buildmesh(BottomOutlet(n*2) + RightWall(n*1.5) + TopWall(n) + Inlet(n));

int[int] rMid = [1,1, 2,2, 3,3, 4,4];
int[int] rUp = [0, 5];                
int[int] rDown = [0, 6];              

mesh3 Th = buildlayers(Th2, nz, zbound=[0, Zmax], labelmid=rMid, labelup=rUp, labeldown=rDown);

fespace Vh(Th, P2);
fespace Ph(Th, P1);

Vh u, v, w;
Vh uu, vv, ww;
Ph p, pp;

real Umax = 1.0;

func real InletProfile3D(real ycoord, real zcoord) {
    return 16.0 * Umax * (ycoord/H) * (1.0 - ycoord/H) * (zcoord/Zmax) * (1.0 - zcoord/Zmax);
}

problem Stokes3D([u, v, w, p], [uu, vv, ww, pp])
    = int3d(Th)(
          dx(u)*dx(uu) + dy(u)*dy(uu) + dz(u)*dz(uu)
        + dx(v)*dx(vv) + dy(v)*dy(vv) + dz(v)*dz(vv)
        + dx(w)*dx(ww) + dy(w)*dy(ww) + dz(w)*dz(ww)
        - p * (dx(uu) + dy(vv) + dz(ww))
        - pp * (dx(u) + dy(v) + dz(w))
        - 1e-8 * p * pp 
    )
    + on(4, u=InletProfile3D(y, z), v=0, w=0)  
    + on(3, u=0, v=0, w=0)                     
    + on(2, u=0, v=0, w=0)                     
    + on(5, 6, u=0, v=0, w=0);
```

**Listing A.4:** Batchelor's Cornerflow Problem - 2D PH Slab ^lst-batchelor-2dphslab

```cpp
load "iovtk"

int numPoints = 74;
real[int] slabX = readfile("usgs.csv");

real slabStartX = slabX[0];      
real slabStartY = slabY[0];       
real slabEndX   = slabX[numPoints-1];
real slabEndY   = slabY[numPoints-1]; 

real xMin = slabStartX - 200.0;  
real xMax = slabEndX;
real yMin = 0.0;        
real yMax = slabStartY; 

border BottomEdge(t=xMin, xMax) { x = t; y = yMin; label = 1; }
border RightEdge(t=yMin, slabEndY) { x = xMax; y = t; label = 5; }

border Slab(t=0, numPoints - 1) {
    real reversedT = (numPoints - 1) - t;
    int i = reversedT;
    real decimal = reversedT - i;

    if (i == numPoints - 1) { 
        x = slabX[i]; 
        y = slabY[i]; 
    } else {
        x = slabX[i]*(1.0 - decimal) + slabX[i+1]*decimal;
        y = slabY[i]*(1.0 - decimal) + slabY[i+1]*decimal;
    }
    label = 2;
}

border TopEdge(t=slabStartX, xMin) { x = t; y = yMax; label = 3; }
border LeftEdge(t=yMax, yMin) { x = xMin; y = t; label = 4; }

mesh Th = buildmesh(BottomEdge(50) + RightEdge(5) + Slab(100) + TopEdge(50) + LeftEdge(30));

real Ux = -5.0; 
real Uy = -5.0; 

fespace Vh(Th, [P2, P2, P1]);
Vh [u, v, p];     
Vh [uu, vv, pp];  

solve Stokes([u, v, p], [uu, vv, pp], solver=sparsesolver) =
    int2d(Th)(
          dx(u)*dx(uu) + dy(u)*dy(uu)  
        + dx(v)*dx(vv) + dy(v)*dy(vv)  
        - p*(dx(uu) + dy(vv))          
        - pp*(dx(u) + dy(v))           
        + 1e-10 * p * pp               
    )
    + on(3, u=0, v=0)                      
    + on(2, u=abs(Ux), v=-abs(Uy));
```

---
← [[6 Conclusion and Recommendations]] · [[Home]] · [[B Additional Figures]] →
