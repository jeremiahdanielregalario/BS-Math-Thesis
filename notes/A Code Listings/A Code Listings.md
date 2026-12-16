---
tags: ["thesis/chapter"]
chapter: "A"
aliases: ["Appendix A"]
---

# Appendix A: Code Listings

This appendix provides the source code developed and utilized throughout this study. It contains the `FreeFem++` implementation scripts, algorithms, and functions referenced in the main text, ensuring complete reproducibility of the computational results and numerical experiments.

Listing [[#^lst-batchelor-block|A.1]] computes the 2D Batchelor cornerflow for the three wedge angles $\alpha = \pi/4$, $\pi/2$ and $3\pi/4$ on the domains described in Section [[5.4 Batchelor's Model on Varying Wedge Angle|5.4]]. It assembles the steady Stokes system in block form, prescribes the slab velocity, the rigid overriding plate and the exact Batchelor velocity on the remaining edges, prints the $L^2$ errors of Table [[5.4 Batchelor's Model on Varying Wedge Angle#^tab-error-analysis|5.2]] against the closed-form solution, and writes each solution to a VTK file for visualization in ParaView. Listing [[#^lst-batchelor-3d|A.2]] extrudes the $\alpha = \pi/4$ wedge in the strike direction and solves the 3D problem, with $\theta$ measured from the slab as in Chapter [[4 Batchelor’s Cornerflow Model|4]]. Both scripts are also in the `code` folder of the repository, together with the mesh-refinement study of Section [[5.4 Batchelor's Model on Varying Wedge Angle#5.4.5 Mesh Refinement and the Corner Singularity|5.4.5]].

**Listing A.1:** Batchelor's Cornerflow Problem - Block VARF Formulation ^lst-batchelor-block

```cpp
// Batchelor cornerflow in 2D for alpha = pi/4, pi/2, 3pi/4 (Table 5.2).
// Run: FreeFem++ batchelor2d.edp -nw
load "iovtk"

real U = 1.0;                       // slab speed
int n = 40;                         // boundary segments per unit length
real[int] alphas = [pi/4, pi/2, 3*pi/4];

// Current case: apex (ax, ay), unit slab direction (sx, sy), and sgn = +1 if
// the overriding plate lies counterclockwise from the slab, -1 otherwise.
real alpha, ax, ay, sx, sy, sgn;
real Dl, Bc, Cc, Dc;                // Batchelor constants (A = 0)

// Polar coordinates about the apex, theta measured from the slab
func rx = x - ax;
func ry = y - ay;
func rr = max(sqrt(rx^2 + ry^2), 1e-14);
func th = atan2(sgn*(sx*ry - sy*rx), sx*rx + sy*ry);
// f(theta) and f'(theta); exact velocity u = f' e_r - f e_theta
macro F(t)  (Bc*sin(t) + Cc*(t)*cos(t) + Dc*(t)*sin(t)) //
macro DF(t) (Bc*cos(t) + Cc*(cos(t) - (t)*sin(t)) + Dc*(sin(t) + (t)*cos(t))) //
func vvx = DF(th)*rx/rr + sgn*F(th)*ry/rr;
func vvy = DF(th)*ry/rr - sgn*F(th)*rx/rr;
func psiEx = rr*F(th);

// Labels: 1 slab (moving), 4 overriding plate (fixed), 2-3 exact velocity
real s2 = sqrt(2.0);
border TriSlab(t=0, 1){ x=t; y=1-t; label=1; }        // pi/4: apex (0,1)
border TriRight(t=0, 1){ x=1; y=t; label=2; }
border TriPlate(t=1, 0){ x=t; y=1; label=4; }
border TrapBottom(t=0, 2){ x=t; y=0; label=2; }       // 3pi/4: apex (1,1)
border TrapSlab(t=0, 1){ x=2-t; y=t; label=1; }
border TrapPlate(t=1, 0){ x=t; y=1; label=4; }
border TrapLeft(t=1, 0){ x=0; y=t; label=3; }

cout << "alpha     DoF     abs L2 error   rel L2 error" << endl;
for (int a = 0; a < 3; a++) {
    alpha = alphas[a];
    mesh Th;
    if (a == 0) {        // triangle, slab dips at 45 degrees
        ax = 0; ay = 1; sx = 1/s2; sy = -1/s2; sgn = 1;
        Th = buildmesh(TriSlab(lrint(n*s2)) + TriRight(n) + TriPlate(n));
    } else if (a == 1) { // unit square: slab on the bottom, plate on the left
        ax = 0; ay = 0; sx = 1; sy = 0; sgn = 1;
        Th = square(n, n);
    } else {             // trapezoid, slab dips at 45 degrees
        ax = 1; ay = 1; sx = 1/s2; sy = -1/s2; sgn = -1;
        Th = buildmesh(TrapBottom(2*n) + TrapSlab(lrint(n*s2))
                       + TrapPlate(n) + TrapLeft(n));
    }
    Dl = alpha^2 - sin(alpha)^2;
    Bc = U*alpha^2/Dl;
    Cc = -U*sin(alpha)^2/Dl;
    Dc = U*(sin(alpha)*cos(alpha) - alpha)/Dl;

    fespace Vh(Th, [P2, P2]);
    fespace Ph(Th, P1);

    varf vK([vx, vy], [wx, wy])
        = int2d(Th)(
              dx(wx)*dx(vx) + dy(wy)*dy(vy)
            + ((dy(wx) + dx(wy))*(dy(vx) + dx(vy)))/2
        )
        + on(2, 3, vx=vvx, vy=vvy)        // exact velocity
        + on(1, vx=U*sx, vy=U*sy)         // subducting slab
        + on(4, vx=0, vy=0);              // rigid overriding plate
    varf vG([p], [wx, wy]) = int2d(Th)( -p*(dx(wx) + dy(wy)) );
    varf vD([vx, vy], [q]) = int2d(Th)( -q*(dx(vx) + dy(vy)) );
    real epsP = 1e-10;                    // pressure penalty (fixes the constant)
    varf vM([p], [q]) = int2d(Th)( epsP*p*q );

    matrix K = vK(Vh, Vh);
    matrix G = vG(Ph, Vh);
    matrix D = vD(Vh, Ph);
    matrix M = vM(Ph, Ph);
    real[int] rhsV = vK(0, Vh);
    real[int] rhsP(Ph.ndof); rhsP = 0;
    matrix S = [ [K, G],
                 [D, M] ];
    real[int] Fv = [rhsV, rhsP];
    set(S, solver=sparsesolver);
    real[int] sol = S^-1 * Fv;

    Vh [vx, vy];
    Ph p;
    vx[] = sol(0 : Vh.ndof-1);
    p[] = sol(Vh.ndof : Vh.ndof+Ph.ndof-1);

    // Errors against the closed-form solution (no interpolation of the reference);
    // qf9pT: interior points only (the exact velocity is undefined at the apex vertex)
    real L2normAnalytic = sqrt( int2d(Th, qft=qf9pT)( vvx^2 + vvy^2 ) );
    real L2errorV = sqrt( int2d(Th, qft=qf9pT)( (vx - vvx)^2 + (vy - vvy)^2 ) );
    real RelL2errorV = L2errorV / L2normAnalytic;
    cout << alpha << "  " << Vh.ndof + Ph.ndof << "  "
         << L2errorV << "  " << RelL2errorV << endl;

    // Export for ParaView
    fespace Sh(Th, P2);
    Sh ex = vvx, ey = vvy, psi = psiEx;
    Sh errU = sqrt((vx - vvx)^2 + (vy - vvy)^2);
    int[int] Order = [1];
    savevtk("Batchelor2D_case" + a + ".vtu", Th, [vx, vy, 0], p, [ex, ey, 0], psi, errU,
            dataname="Velocity Pressure Analytic_Velocity Stream_Function Error",
            order=Order);
}
```

**Listing A.2:** Batchelor's Cornerflow Problem - 3D ^lst-batchelor-3d

```cpp
load "msh3"
load "iovtk"

real alpha = pi/4;       
real U = 1.0;            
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

// theta is measured from the slab (theta = 0) to the overriding plate (theta = alpha)
func real theta(real x, real y) { 
    return alpha + atan2(y - H, x); 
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
    return vr(rr, th) * (x/rr) - vth(rr, th) * ((y-H)/rr);
}

func real exactV(real x, real y) {
    real rr = r(x,y);
    if(rr < 1e-6) return 0;
    real th = theta(x,y);
    return vr(rr, th) * ((y-H)/rr) + vth(rr, th) * (x/rr);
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

int[int] Order = [1];
savevtk("Batchelor3D.vtu", Th, [u, v, w], p, dataname="Velocity Pressure", order=Order);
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
