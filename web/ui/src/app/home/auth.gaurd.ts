import { Injectable } from '@angular/core';
import { ActivatedRouteSnapshot, CanActivate, Router, RouterStateSnapshot } from '@angular/router';
import { Observable } from 'rxjs';
import { map, take } from 'rxjs/operators';
import { OpportunitiesService } from "../shared/services/opportunities-service/opportunities.service";
import { CommonServiceService } from '../shared/services/common/common-service.service';
import { Subscription } from 'rxjs';


@Injectable(
  {
    providedIn: 'root'
  }
)
export class AuthGuard implements CanActivate {
    constructor( private router: Router,
      private opService: OpportunitiesService,
      private common : CommonServiceService
    ) { }

    canActivate(next: ActivatedRouteSnapshot, state: RouterStateSnapshot): Observable<boolean> | boolean {
        this.opService.checkLoginAndUser();

        return this.opService.getLoginAndUser().
            pipe(map(data => {
                console.log("gggg")
                if (data['login'] === true) {
                    // this.router.navigate(['/']);
                    this.common.setLocalData(data, 0);
                    return true;
                }

                return false;
            }
          )

        );
    }
}

@Injectable({
  providedIn: 'root'
}
)
export class AuthGuardHome implements CanActivate {
    constructor( private router: Router,
      private opService: OpportunitiesService,
      private common : CommonServiceService
    ) { }

    canActivate(next: ActivatedRouteSnapshot, state: RouterStateSnapshot): Observable<boolean> | boolean {
        this.opService.checkLoginAndUser();

        return this.opService.getLoginAndUser().
            pipe(map(data => {
                console.log("gggg")
                if (data['login']) {
                      this.common.setLocalData(data, 0);
                    if(data['usertype'] === 'analyst') {
                      console.log("gggg")
                      this.router.navigate(['/analyst-page']);
                    } else {
                      this.router.navigate(['/']);
                    }

                    return true;
                } else {
                      this.common.delLocalData(0);
                }
                return false;
            }
          )

        );
    }
}
