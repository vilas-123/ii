
import { Injectable } from '@angular/core';
import { CanActivateChild, ActivatedRouteSnapshot, RouterStateSnapshot } from '@angular/router';
import { CommonServiceService } from "../../shared/services/common/common-service.service";

@Injectable({
  providedIn: 'root'
})
export class V3AuthGuardService implements CanActivateChild{

  constructor(private commonService: CommonServiceService) { }

  canActivateChild(route: ActivatedRouteSnapshot, state: RouterStateSnapshot): boolean {
    if (this.commonService.accountId)
      return true;
    else 
      return false;
  }
}
