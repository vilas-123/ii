(window["webpackJsonp"] = window["webpackJsonp"] || []).push([["main"],{

/***/ "./src/$$_lazy_route_resource lazy recursive":
/*!**********************************************************!*\
  !*** ./src/$$_lazy_route_resource lazy namespace object ***!
  \**********************************************************/
/*! no static exports found */
/***/ (function(module, exports) {

function webpackEmptyAsyncContext(req) {
	// Here Promise.resolve().then() is used instead of new Promise() to prevent
	// uncaught exception popping up in devtools
	return Promise.resolve().then(function() {
		var e = new Error('Cannot find module "' + req + '".');
		e.code = 'MODULE_NOT_FOUND';
		throw e;
	});
}
webpackEmptyAsyncContext.keys = function() { return []; };
webpackEmptyAsyncContext.resolve = webpackEmptyAsyncContext;
module.exports = webpackEmptyAsyncContext;
webpackEmptyAsyncContext.id = "./src/$$_lazy_route_resource lazy recursive";

/***/ }),

/***/ "./src/app/app-routing.module.ts":
/*!***************************************!*\
  !*** ./src/app/app-routing.module.ts ***!
  \***************************************/
/*! exports provided: AppRoutingModule */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "AppRoutingModule", function() { return AppRoutingModule; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _angular_router__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! @angular/router */ "./node_modules/@angular/router/fesm5/router.js");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};


var routes = [];
var AppRoutingModule = /** @class */ (function () {
    function AppRoutingModule() {
    }
    AppRoutingModule = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["NgModule"])({
            imports: [_angular_router__WEBPACK_IMPORTED_MODULE_1__["RouterModule"].forRoot(routes)],
            exports: [_angular_router__WEBPACK_IMPORTED_MODULE_1__["RouterModule"]]
        })
    ], AppRoutingModule);
    return AppRoutingModule;
}());



/***/ }),

/***/ "./src/app/app.component.css":
/*!***********************************!*\
  !*** ./src/app/app.component.css ***!
  \***********************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = ""

/***/ }),

/***/ "./src/app/app.component.html":
/*!************************************!*\
  !*** ./src/app/app.component.html ***!
  \************************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = "<div class=\"ui active dimmer\" *ngIf=\"common.showloader\">\n  <div class=\"ui loader\"></div>\n</div>\n<app-header></app-header>\n<router-outlet></router-outlet>\n"

/***/ }),

/***/ "./src/app/app.component.ts":
/*!**********************************!*\
  !*** ./src/app/app.component.ts ***!
  \**********************************/
/*! exports provided: AppComponent */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "AppComponent", function() { return AppComponent; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _shared_services_common_common_service_service__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! ./shared/services/common/common-service.service */ "./src/app/shared/services/common/common-service.service.ts");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (undefined && undefined.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};


var AppComponent = /** @class */ (function () {
    function AppComponent(common) {
        this.common = common;
        this.title = 'app';
    }
    AppComponent = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Component"])({
            selector: 'app-root',
            template: __webpack_require__(/*! ./app.component.html */ "./src/app/app.component.html"),
            styles: [__webpack_require__(/*! ./app.component.css */ "./src/app/app.component.css")]
        }),
        __metadata("design:paramtypes", [_shared_services_common_common_service_service__WEBPACK_IMPORTED_MODULE_1__["CommonServiceService"]])
    ], AppComponent);
    return AppComponent;
}());



/***/ }),

/***/ "./src/app/app.module.ts":
/*!*******************************!*\
  !*** ./src/app/app.module.ts ***!
  \*******************************/
/*! exports provided: AppModule */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "AppModule", function() { return AppModule; });
/* harmony import */ var _angular_platform_browser__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/platform-browser */ "./node_modules/@angular/platform-browser/fesm5/platform-browser.js");
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _angular_router__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! @angular/router */ "./node_modules/@angular/router/fesm5/router.js");
/* harmony import */ var _app_component__WEBPACK_IMPORTED_MODULE_3__ = __webpack_require__(/*! ./app.component */ "./src/app/app.component.ts");
/* harmony import */ var _shared_shared_module__WEBPACK_IMPORTED_MODULE_4__ = __webpack_require__(/*! ./shared/shared.module */ "./src/app/shared/shared.module.ts");
/* harmony import */ var ng2_semantic_ui__WEBPACK_IMPORTED_MODULE_5__ = __webpack_require__(/*! ng2-semantic-ui */ "./node_modules/ng2-semantic-ui/dist/public.js");
/* harmony import */ var _app_routing_module__WEBPACK_IMPORTED_MODULE_6__ = __webpack_require__(/*! ./app-routing.module */ "./src/app/app-routing.module.ts");
/* harmony import */ var _home_home_module__WEBPACK_IMPORTED_MODULE_7__ = __webpack_require__(/*! ./home/home.module */ "./src/app/home/home.module.ts");
/* harmony import */ var _company_details_company_details_module__WEBPACK_IMPORTED_MODULE_8__ = __webpack_require__(/*! ./company-details/company-details.module */ "./src/app/company-details/company-details.module.ts");
/* harmony import */ var ngx_socket_io__WEBPACK_IMPORTED_MODULE_9__ = __webpack_require__(/*! ngx-socket-io */ "./node_modules/ngx-socket-io/index.js");
/* harmony import */ var _environments_environment__WEBPACK_IMPORTED_MODULE_10__ = __webpack_require__(/*! ../environments/environment */ "./src/environments/environment.ts");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};











var config = { url: _environments_environment__WEBPACK_IMPORTED_MODULE_10__["environment"].ws_url, options: { transports: ['websocket'] } };
var AppModule = /** @class */ (function () {
    function AppModule() {
    }
    AppModule = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_1__["NgModule"])({
            declarations: [
                _app_component__WEBPACK_IMPORTED_MODULE_3__["AppComponent"]
            ],
            imports: [
                _angular_platform_browser__WEBPACK_IMPORTED_MODULE_0__["BrowserModule"],
                _shared_shared_module__WEBPACK_IMPORTED_MODULE_4__["SharedModule"],
                ng2_semantic_ui__WEBPACK_IMPORTED_MODULE_5__["SuiModule"],
                _angular_router__WEBPACK_IMPORTED_MODULE_2__["RouterModule"],
                _app_routing_module__WEBPACK_IMPORTED_MODULE_6__["AppRoutingModule"],
                _home_home_module__WEBPACK_IMPORTED_MODULE_7__["HomeModule"],
                ngx_socket_io__WEBPACK_IMPORTED_MODULE_9__["SocketIoModule"].forRoot(config),
                _company_details_company_details_module__WEBPACK_IMPORTED_MODULE_8__["CompanyDetailsModule"]
            ],
            providers: [],
            bootstrap: [_app_component__WEBPACK_IMPORTED_MODULE_3__["AppComponent"]]
        })
    ], AppModule);
    return AppModule;
}());



/***/ }),

/***/ "./src/app/company-details/company-details-routing.module.ts":
/*!*******************************************************************!*\
  !*** ./src/app/company-details/company-details-routing.module.ts ***!
  \*******************************************************************/
/*! exports provided: CompanyDetailsRoutingModule */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "CompanyDetailsRoutingModule", function() { return CompanyDetailsRoutingModule; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _angular_common__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! @angular/common */ "./node_modules/@angular/common/fesm5/common.js");
/* harmony import */ var _angular_router__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! @angular/router */ "./node_modules/@angular/router/fesm5/router.js");
/* harmony import */ var _components_company_details_company_details_component__WEBPACK_IMPORTED_MODULE_3__ = __webpack_require__(/*! ./components/company-details/company-details.component */ "./src/app/company-details/components/company-details/company-details.component.ts");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};




var routes = [
    { path: "company-details/:id", component: _components_company_details_company_details_component__WEBPACK_IMPORTED_MODULE_3__["CompanyDetailsComponent"] }
];
var CompanyDetailsRoutingModule = /** @class */ (function () {
    function CompanyDetailsRoutingModule() {
    }
    CompanyDetailsRoutingModule = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["NgModule"])({
            imports: [
                _angular_common__WEBPACK_IMPORTED_MODULE_1__["CommonModule"],
                _angular_router__WEBPACK_IMPORTED_MODULE_2__["RouterModule"].forRoot(routes, { useHash: true })
            ],
            exports: [_angular_router__WEBPACK_IMPORTED_MODULE_2__["RouterModule"]],
            declarations: []
        })
    ], CompanyDetailsRoutingModule);
    return CompanyDetailsRoutingModule;
}());



/***/ }),

/***/ "./src/app/company-details/company-details.module.ts":
/*!***********************************************************!*\
  !*** ./src/app/company-details/company-details.module.ts ***!
  \***********************************************************/
/*! exports provided: CompanyDetailsModule */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "CompanyDetailsModule", function() { return CompanyDetailsModule; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _angular_common__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! @angular/common */ "./node_modules/@angular/common/fesm5/common.js");
/* harmony import */ var _components_company_details_company_details_component__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! ./components/company-details/company-details.component */ "./src/app/company-details/components/company-details/company-details.component.ts");
/* harmony import */ var _company_details_routing_module__WEBPACK_IMPORTED_MODULE_3__ = __webpack_require__(/*! .//company-details-routing.module */ "./src/app/company-details/company-details-routing.module.ts");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};




var CompanyDetailsModule = /** @class */ (function () {
    function CompanyDetailsModule() {
    }
    CompanyDetailsModule = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["NgModule"])({
            imports: [
                _angular_common__WEBPACK_IMPORTED_MODULE_1__["CommonModule"],
                _company_details_routing_module__WEBPACK_IMPORTED_MODULE_3__["CompanyDetailsRoutingModule"]
            ],
            declarations: [_components_company_details_company_details_component__WEBPACK_IMPORTED_MODULE_2__["CompanyDetailsComponent"]]
        })
    ], CompanyDetailsModule);
    return CompanyDetailsModule;
}());



/***/ }),

/***/ "./src/app/company-details/components/company-details/company-details.component.css":
/*!******************************************************************************************!*\
  !*** ./src/app/company-details/components/company-details/company-details.component.css ***!
  \******************************************************************************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = ""

/***/ }),

/***/ "./src/app/company-details/components/company-details/company-details.component.html":
/*!*******************************************************************************************!*\
  !*** ./src/app/company-details/components/company-details/company-details.component.html ***!
  \*******************************************************************************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = "<p>\n  company-details works!\n</p>\n"

/***/ }),

/***/ "./src/app/company-details/components/company-details/company-details.component.ts":
/*!*****************************************************************************************!*\
  !*** ./src/app/company-details/components/company-details/company-details.component.ts ***!
  \*****************************************************************************************/
/*! exports provided: CompanyDetailsComponent */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "CompanyDetailsComponent", function() { return CompanyDetailsComponent; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _shared_services_opportunities_service_opportunities_service__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! ../../../shared/services/opportunities-service/opportunities.service */ "./src/app/shared/services/opportunities-service/opportunities.service.ts");
/* harmony import */ var _services_company_details_service__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! ../../services/company-details.service */ "./src/app/company-details/services/company-details.service.ts");
/* harmony import */ var _shared_services_common_common_service_service__WEBPACK_IMPORTED_MODULE_3__ = __webpack_require__(/*! ../../../shared/services/common/common-service.service */ "./src/app/shared/services/common/common-service.service.ts");
/* harmony import */ var _angular_router__WEBPACK_IMPORTED_MODULE_4__ = __webpack_require__(/*! @angular/router */ "./node_modules/@angular/router/fesm5/router.js");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (undefined && undefined.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};





var CompanyDetailsComponent = /** @class */ (function () {
    function CompanyDetailsComponent(opService, common, companyDetailsService, route, router) {
        this.opService = opService;
        this.common = common;
        this.companyDetailsService = companyDetailsService;
        this.route = route;
        this.router = router;
        console.log("hello");
    }
    CompanyDetailsComponent.prototype.ngOnInit = function () {
        var _this = this;
        //get routing parameters
        this.route.params.subscribe(function (params) {
            if (params['id']) {
                console.log("id", params['id']);
                _this.companyDetailsService.sendInit({ "query": "", "account_id": params['id'] });
            }
            else {
                _this.router.navigate(['/']);
            }
        });
    };
    CompanyDetailsComponent = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Component"])({
            selector: 'app-company-details',
            template: __webpack_require__(/*! ./company-details.component.html */ "./src/app/company-details/components/company-details/company-details.component.html"),
            styles: [__webpack_require__(/*! ./company-details.component.css */ "./src/app/company-details/components/company-details/company-details.component.css")]
        }),
        __metadata("design:paramtypes", [_shared_services_opportunities_service_opportunities_service__WEBPACK_IMPORTED_MODULE_1__["OpportunitiesService"],
            _shared_services_common_common_service_service__WEBPACK_IMPORTED_MODULE_3__["CommonServiceService"],
            _services_company_details_service__WEBPACK_IMPORTED_MODULE_2__["CompanyDetailsService"],
            _angular_router__WEBPACK_IMPORTED_MODULE_4__["ActivatedRoute"],
            _angular_router__WEBPACK_IMPORTED_MODULE_4__["Router"]])
    ], CompanyDetailsComponent);
    return CompanyDetailsComponent;
}());



/***/ }),

/***/ "./src/app/company-details/services/company-details.service.ts":
/*!*********************************************************************!*\
  !*** ./src/app/company-details/services/company-details.service.ts ***!
  \*********************************************************************/
/*! exports provided: CompanyDetailsService */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "CompanyDetailsService", function() { return CompanyDetailsService; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var ngx_socket_io__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! ngx-socket-io */ "./node_modules/ngx-socket-io/index.js");
/* harmony import */ var rxjs_operators__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! rxjs/operators */ "./node_modules/rxjs/_esm5/operators/index.js");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (undefined && undefined.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};



var CompanyDetailsService = /** @class */ (function () {
    function CompanyDetailsService(socket) {
        this.socket = socket;
    }
    CompanyDetailsService.prototype.getInit = function () {
        return this.socket
            .fromEvent("intial_data")
            .pipe(Object(rxjs_operators__WEBPACK_IMPORTED_MODULE_2__["map"])(function (data) { return data; }));
    };
    CompanyDetailsService.prototype.sendInit = function (query) {
        this.socket.emit("send_query", query);
    };
    CompanyDetailsService = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Injectable"])({
            providedIn: 'root'
        }),
        __metadata("design:paramtypes", [ngx_socket_io__WEBPACK_IMPORTED_MODULE_1__["Socket"]])
    ], CompanyDetailsService);
    return CompanyDetailsService;
}());



/***/ }),

/***/ "./src/app/home/components/account-name/account-name.component.css":
/*!*************************************************************************!*\
  !*** ./src/app/home/components/account-name/account-name.component.css ***!
  \*************************************************************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = ""

/***/ }),

/***/ "./src/app/home/components/account-name/account-name.component.html":
/*!**************************************************************************!*\
  !*** ./src/app/home/components/account-name/account-name.component.html ***!
  \**************************************************************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = "<div class=\"ui row\">\n    <div class=\"ui one column grid mx-0\">\n      <h1 class=\"account-title column\">{{title}}</h1>\n    </div>\n    <div class=\"doubling stackable three column ui grid mx-0\">\n\n      <div class=\"column card-anm\" #columnAnim1 id=\"custom-padd\" *ngFor=\"let accountData of companies\">\n          <div class=\"search-result-block bg-fff rounded w-100 pull-left\" (click)=\"onCardClick(columnAnim1,accountData)\">\n            <div class=\"search-top-section w-100 pull-left search-common-padd\">\n                <div class=\"pull-left search-company-logo\">\n                  <img [src]=\"accountData.logo_path\" class=\"w-100 d-inline-block\" alt=\"img\">\n                </div>\n                <div class=\"pull-right notification relative\" *ngIf=\"accountData.notification\">\n                  <a class=\"ui mini empty circular label absolute custom-notice-dot\" [ngClass]=\"(accountData.notificationstate=='active')?'green':'red'\"></a>\n                  <i class=\"bell icon\"></i>\n                </div>\n              </div>\n              <div class=\"search-middle-section search-common-padd w-100 pull-left\">\n                <div class=\"account-head-val search-heads-vall ellipsis\">{{accountData.account_name}}</div>\n              </div>\n              <div class=\"search-bottom-section w-100 pull-left\">\n                <div class=\"opportunties-head-val search-heads-vall search-heads-vall-num\">{{accountData.opportunities_in_pipelines}}</div>\n                <div class=\"opportunties-head search-heads\">Opportunties</div>\n              </div>\n              <!-- <div class=\"search-result-arrow pull-right\"></div> -->\n              <div class=\"arrow bottom-right absolute black hover-blue\"><svg height=\"13\" viewBox=\"0 0 18 13\" width=\"18\" xmlns=\"http://www.w3.org/2000/svg\"><defs><style> .cls-1 { fill: #4c4c4c; fill-rule: evenodd; } </style></defs><path class=\"cls-1\" d=\"M12.107,0.19a0.623,0.623,0,0,0-.907,0,0.672,0.672,0,0,0,0,.923l4.6,4.73H0.622A0.641,0.641,0,0,0-.014,6.5a0.648,0.648,0,0,0,.635.662H15.8l-4.6,4.722a0.683,0.683,0,0,0,0,.933,0.623,0.623,0,0,0,.907,0L17.8,6.964a0.655,0.655,0,0,0,0-.924Z\" data-name=\"Forma 1 copy 15\" id=\"Forma_1_copy_15\"></path></svg></div>\n          </div>\n        </div>\n\n\n    </div>\n  </div>\n"

/***/ }),

/***/ "./src/app/home/components/account-name/account-name.component.ts":
/*!************************************************************************!*\
  !*** ./src/app/home/components/account-name/account-name.component.ts ***!
  \************************************************************************/
/*! exports provided: AccountNameComponent */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "AccountNameComponent", function() { return AccountNameComponent; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _angular_router__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! @angular/router */ "./node_modules/@angular/router/fesm5/router.js");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (undefined && undefined.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};



var AccountNameComponent = /** @class */ (function () {
    function AccountNameComponent(router) {
        this.router = router;
        this.title = "Account Name";
        this.pageIsOpen = false;
    }
    AccountNameComponent.prototype.ngOnInit = function () {
        this.windowWidth = window.innerWidth;
        this.windowHeight = window.innerHeight;
        this.cover = document.getElementById('cover');
    };
    /* When a card is clicked */
    AccountNameComponent.prototype.onCardClick = function (card, accountData) {
        var _this = this;
        this.currentCard = card;
        this.animateOutCard();
        setTimeout(function () {
            _this.animateCoverUp(_this.currentCard);
        }, 200);
        setTimeout(function () {
            _this.router.navigate(['/company-details/' + accountData.account_id]);
        }, 500);
    };
    AccountNameComponent.prototype.animateCoverUp = function (card) {
        var _this = this;
        var cardPosition = card.getBoundingClientRect();
        var cardStyle = getComputedStyle(card);
        this.setCoverPosition(cardPosition);
        this.setCoverColor(cardStyle);
        this.scaleCoverToFillWindow(cardPosition);
        setTimeout(function () {
            window.scroll(0, 0);
            _this.pageIsOpen = true;
        }, 300);
    };
    AccountNameComponent.prototype.setCoverPosition = function (cardPosition) {
        this.cover.style.left = cardPosition.left + 'px';
        this.cover.style.top = cardPosition.top + 'px';
        this.cover.style.width = cardPosition.width + 'px';
        this.cover.style.height = cardPosition.height + 'px';
    };
    AccountNameComponent.prototype.setCoverColor = function (cardStyle) {
        this.cover.style.backgroundColor = cardStyle.backgroundColor;
    };
    AccountNameComponent.prototype.scaleCoverToFillWindow = function (cardPosition) {
        var scaleX = this.windowWidth / cardPosition.width;
        var scaleY = this.windowHeight / cardPosition.height;
        var offsetX = (this.windowWidth / 2 - cardPosition.width / 2 - cardPosition.left) / scaleX;
        var offsetY = (this.windowHeight / 2 - cardPosition.height / 2 - cardPosition.top) / scaleY;
        this.cover.style.transform = 'scaleX(' + scaleX + ') scaleY(' + scaleY + ') translate3d(' + (offsetX) + 'px, ' + (offsetY) + 'px, 0px)';
    };
    AccountNameComponent.prototype.resize = function () {
        if (this.pageIsOpen) {
            var cardPosition = this.cover.getBoundingClientRect();
            this.setCoverPosition(cardPosition);
            this.scaleCoverToFillWindow(cardPosition);
        }
        this.windowWidth = window.innerWidth;
        this.windowHeight = window.innerHeight;
    };
    AccountNameComponent.prototype.animateOutCard = function () {
        var animCards = document.getElementsByClassName('card-anm');
        for (var i = 0; i < animCards.length; i++) {
            this.addClass(animCards[i]);
        }
    };
    AccountNameComponent.prototype.addClass = function (el) {
        setTimeout(function () {
            el.classList.add('out');
        }, 100);
    };
    __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Input"])(),
        __metadata("design:type", Object)
    ], AccountNameComponent.prototype, "companies", void 0);
    AccountNameComponent = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Component"])({
            selector: 'app-account-name',
            template: __webpack_require__(/*! ./account-name.component.html */ "./src/app/home/components/account-name/account-name.component.html"),
            styles: [__webpack_require__(/*! ./account-name.component.css */ "./src/app/home/components/account-name/account-name.component.css")]
        }),
        __metadata("design:paramtypes", [_angular_router__WEBPACK_IMPORTED_MODULE_1__["Router"]])
    ], AccountNameComponent);
    return AccountNameComponent;
}());



/***/ }),

/***/ "./src/app/home/components/home/home.component.css":
/*!*********************************************************!*\
  !*** ./src/app/home/components/home/home.component.css ***!
  \*********************************************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = ""

/***/ }),

/***/ "./src/app/home/components/home/home.component.html":
/*!**********************************************************!*\
  !*** ./src/app/home/components/home/home.component.html ***!
  \**********************************************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = "<div id=\"cover\" class=\"cover\"></div>\n\n<div class=\"search-result-section w-100\" [style.padding-top.px]=\"headSpace\">\n    <div class=\"ui container home-padd\" id=\"container\">\n      <app-opportunities [opportunitie]=\"allData.opportunities\"></app-opportunities>\n      <app-account-name [companies]=\"allData.companies\"></app-account-name>\n    </div>\n</div>\n"

/***/ }),

/***/ "./src/app/home/components/home/home.component.ts":
/*!********************************************************!*\
  !*** ./src/app/home/components/home/home.component.ts ***!
  \********************************************************/
/*! exports provided: HomeComponent */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "HomeComponent", function() { return HomeComponent; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _shared_services_opportunities_service_opportunities_service__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! ../../../shared/services/opportunities-service/opportunities.service */ "./src/app/shared/services/opportunities-service/opportunities.service.ts");
/* harmony import */ var _shared_services_common_common_service_service__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! ../../../shared/services/common/common-service.service */ "./src/app/shared/services/common/common-service.service.ts");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (undefined && undefined.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};



var HomeComponent = /** @class */ (function () {
    function HomeComponent(opService, common) {
        this.opService = opService;
        this.common = common;
        this.title = 'ASMI';
        this.allData = { "opportunities": { "opportunities_in_pipelines": {}, "total": {} }, "companies": [{ "company_info": {}, "account_id": "", "opportunities_in_pipelines": 0, "logo_path": "", "account_name": "" }] };
        this.opportunitie = { "opportunities_in_pipelines": {}, "total": {} };
    }
    HomeComponent.prototype.ngOnDestroy = function () {
        this.opSubscription.unsubscribe();
    };
    HomeComponent.prototype.ngOnInit = function () {
        var _this = this;
        this.winHT = window.innerHeight;
        this.winWT = window.innerWidth;
        this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
        this.resultHT = this.winHT - this.headerHt;
        if (this.winWT <= 768) {
            this.headSpace = this.headerHt + 30;
        }
        else {
            this.headSpace = this.headerHt;
        }
        this.opService.sendInit({});
        // this.common.showloader = fa;
        this.opSubscription = this.opService.getInit().subscribe(function (msg) {
            _this.common.showloader = false;
            console.log("asasASAsAASASAAS", msg);
            _this.allData = msg;
        });
    };
    HomeComponent = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Component"])({
            selector: 'app-home',
            template: __webpack_require__(/*! ./home.component.html */ "./src/app/home/components/home/home.component.html"),
            styles: [__webpack_require__(/*! ./home.component.css */ "./src/app/home/components/home/home.component.css")]
        }),
        __metadata("design:paramtypes", [_shared_services_opportunities_service_opportunities_service__WEBPACK_IMPORTED_MODULE_1__["OpportunitiesService"],
            _shared_services_common_common_service_service__WEBPACK_IMPORTED_MODULE_2__["CommonServiceService"]])
    ], HomeComponent);
    return HomeComponent;
}());



/***/ }),

/***/ "./src/app/home/home-routing.module.ts":
/*!*********************************************!*\
  !*** ./src/app/home/home-routing.module.ts ***!
  \*********************************************/
/*! exports provided: HomeRoutingModule */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "HomeRoutingModule", function() { return HomeRoutingModule; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _angular_router__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! @angular/router */ "./node_modules/@angular/router/fesm5/router.js");
/* harmony import */ var _components_home_home_component__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! ./components/home/home.component */ "./src/app/home/components/home/home.component.ts");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};



var routes = [
    { path: "", component: _components_home_home_component__WEBPACK_IMPORTED_MODULE_2__["HomeComponent"] }
];
var HomeRoutingModule = /** @class */ (function () {
    function HomeRoutingModule() {
    }
    HomeRoutingModule = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["NgModule"])({
            imports: [_angular_router__WEBPACK_IMPORTED_MODULE_1__["RouterModule"].forRoot(routes, { useHash: true })],
            exports: [_angular_router__WEBPACK_IMPORTED_MODULE_1__["RouterModule"]]
        })
    ], HomeRoutingModule);
    return HomeRoutingModule;
}());



/***/ }),

/***/ "./src/app/home/home.module.ts":
/*!*************************************!*\
  !*** ./src/app/home/home.module.ts ***!
  \*************************************/
/*! exports provided: HomeModule */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "HomeModule", function() { return HomeModule; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _angular_common__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! @angular/common */ "./node_modules/@angular/common/fesm5/common.js");
/* harmony import */ var _components_account_name_account_name_component__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! ./components/account-name/account-name.component */ "./src/app/home/components/account-name/account-name.component.ts");
/* harmony import */ var _home_routing_module__WEBPACK_IMPORTED_MODULE_3__ = __webpack_require__(/*! .//home-routing.module */ "./src/app/home/home-routing.module.ts");
/* harmony import */ var _components_home_home_component__WEBPACK_IMPORTED_MODULE_4__ = __webpack_require__(/*! ./components/home/home.component */ "./src/app/home/components/home/home.component.ts");
/* harmony import */ var _shared_shared_module__WEBPACK_IMPORTED_MODULE_5__ = __webpack_require__(/*! ../shared/shared.module */ "./src/app/shared/shared.module.ts");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};






var HomeModule = /** @class */ (function () {
    function HomeModule() {
    }
    HomeModule = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["NgModule"])({
            imports: [
                _angular_common__WEBPACK_IMPORTED_MODULE_1__["CommonModule"],
                _home_routing_module__WEBPACK_IMPORTED_MODULE_3__["HomeRoutingModule"],
                _shared_shared_module__WEBPACK_IMPORTED_MODULE_5__["SharedModule"]
            ],
            declarations: [_components_account_name_account_name_component__WEBPACK_IMPORTED_MODULE_2__["AccountNameComponent"], _components_home_home_component__WEBPACK_IMPORTED_MODULE_4__["HomeComponent"]]
        })
    ], HomeModule);
    return HomeModule;
}());



/***/ }),

/***/ "./src/app/shared/components/header/header.component.html":
/*!****************************************************************!*\
  !*** ./src/app/shared/components/header/header.component.html ***!
  \****************************************************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = "<div class=\"header-section\">\n    <div class=\"ui container\" id=\"container\">\n      <div id=\"custom-padd\">\n          <div class=\"custom-menu-style w-100 text-center\">\n            <div class=\"pull-left logo-custom\">\n              <img [src]=\"logo_path\">\n            </div>\n            <div class=\"custom-search-box d-inline-block\">\n              <div class=\"ui left icon input  search-block d-inline-block w-100\">\n                <input type=\"text\" id=\"search-box\" #query placeholder=\"Search by company\" (keyup)=\"sendQuery($event,query);\">\n                <i class=\"search icon menu-search-icon\"></i>\n              </div>\n            </div>\n            <div class=\"pull-right user-detail\">\n              <button class=\"ui grey basic button  white\" id=\"generate-report-btn\" *ngIf = \"location == '/Companyinfo' \">Generate report</button>\n              <a class=\"ui black large circular label\">{{userName}}</a>\n            </div>\n          </div>\n      </div>\n    </div>\n</div>\n"

/***/ }),

/***/ "./src/app/shared/components/header/header.component.ts":
/*!**************************************************************!*\
  !*** ./src/app/shared/components/header/header.component.ts ***!
  \**************************************************************/
/*! exports provided: HeaderComponent */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "HeaderComponent", function() { return HeaderComponent; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _angular_router__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! @angular/router */ "./node_modules/@angular/router/fesm5/router.js");
/* harmony import */ var _services_header_service_header_service__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! ../../services/header-service/header.service */ "./src/app/shared/services/header-service/header.service.ts");
/* harmony import */ var _services_common_common_service_service__WEBPACK_IMPORTED_MODULE_3__ = __webpack_require__(/*! ../../services/common/common-service.service */ "./src/app/shared/services/common/common-service.service.ts");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (undefined && undefined.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};




var HeaderComponent = /** @class */ (function () {
    function HeaderComponent(router, _routerAct, headerService, common) {
        this.router = router;
        this._routerAct = _routerAct;
        this.headerService = headerService;
        this.common = common;
    }
    HeaderComponent.prototype.ngOnInit = function () {
        var _this = this;
        this.logo_path = "../assets/images/asmi-logo.png";
        this.userName = "A";
        this.router.events.subscribe(function (events) { if (events instanceof _angular_router__WEBPACK_IMPORTED_MODULE_1__["NavigationEnd"]) {
            _this.location = events.url;
        } });
    };
    HeaderComponent.prototype.sendQuery = function (event, query) {
        if (event.keyCode == 13 && !this.common.isEmpty(query)) {
            var data = { "query": query.value };
            this.headerService.sendQuery(data);
        }
    };
    HeaderComponent = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Component"])({
            selector: 'app-header',
            template: __webpack_require__(/*! ./header.component.html */ "./src/app/shared/components/header/header.component.html"),
        }),
        __metadata("design:paramtypes", [_angular_router__WEBPACK_IMPORTED_MODULE_1__["Router"],
            _angular_router__WEBPACK_IMPORTED_MODULE_1__["ActivatedRoute"],
            _services_header_service_header_service__WEBPACK_IMPORTED_MODULE_2__["HeaderService"],
            _services_common_common_service_service__WEBPACK_IMPORTED_MODULE_3__["CommonServiceService"]])
    ], HeaderComponent);
    return HeaderComponent;
}());



/***/ }),

/***/ "./src/app/shared/components/opportunities/opportunities.component.css":
/*!*****************************************************************************!*\
  !*** ./src/app/shared/components/opportunities/opportunities.component.css ***!
  \*****************************************************************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = ""

/***/ }),

/***/ "./src/app/shared/components/opportunities/opportunities.component.html":
/*!******************************************************************************!*\
  !*** ./src/app/shared/components/opportunities/opportunities.component.html ***!
  \******************************************************************************/
/*! no static exports found */
/***/ (function(module, exports) {

module.exports = "<div class=\"ui row\">\n    <div class=\"doubling stackable three column ui grid mx-0\">\n\n    <div class=\"column card-anm\" id=\"custom-padd\">\n        <div class=\"opportunities-secton w-100\">\n          <div class=\"total-opportunities-secton rounded common-opportunities-style w-100 \">\n            <div class=\"ui two column grid m-0\">\n              <div class=\"column p-0 m-0\">\n                <div class=\"opportunities-count opportunities-common-style search-heads-vall color-light-red \">{{opportunitie.opportunities_in_pipelines.count}}</div>\n                <div class=\"opportunities-count-head search-heads opportunities-min-ht color-fff\">Opportunities in pipeline</div>\n              </div>\n              <div class=\"column p-0 m-0\">\n                <div class=\"opportunities-value opportunities-common-style search-heads-vall\"\n                  [ngClass]=\"'color-light-red'\" >\n                      {{opportunitie.opportunities_in_pipelines.mrc | currency: 'USD'}}\n                </div>\n                <div class=\"opportunities-value-head search-heads opportunities-min-ht color-light-green\"\n                  [ngClass]=\"'color-light-red'\" >\n                  Million\n                </div>\n              </div>\n            </div>\n          </div>\n        </div>\n      </div>\n\n      <div class=\"column card-anm\" id=\"custom-padd\">\n          <div class=\"opportunities-secton w-100\">\n            <div class=\"total-opportunities-secton rounded common-opportunities-style w-100 \">\n              <div class=\"ui two column grid m-0\">\n                <div class=\"column p-0 m-0\">\n                  <div class=\"opportunities-count opportunities-common-style search-heads-vall color-light-green \">{{opportunitie.total.count}}</div>\n                  <div class=\"opportunities-count-head search-heads opportunities-min-ht color-fff\">Total Opportunities</div>\n                </div>\n                <div class=\"column p-0 m-0\">\n                  <div class=\"opportunities-value opportunities-common-style search-heads-vall\"\n                    [ngClass]=\"'color-light-green'\" >\n                        {{opportunitie.total.mrc | currency: 'USD'}}\n                  </div>\n                  <div class=\"opportunities-value-head search-heads opportunities-min-ht color-light-green\"\n                    [ngClass]=\"'color-light-green'\" >\n                    Million\n                  </div>\n                </div>\n              </div>\n            </div>\n          </div>\n        </div>\n\n    </div>\n</div>\n"

/***/ }),

/***/ "./src/app/shared/components/opportunities/opportunities.component.ts":
/*!****************************************************************************!*\
  !*** ./src/app/shared/components/opportunities/opportunities.component.ts ***!
  \****************************************************************************/
/*! exports provided: OpportunitiesComponent */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "OpportunitiesComponent", function() { return OpportunitiesComponent; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _services_opportunities_service_opportunities_service__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! ../../services/opportunities-service/opportunities.service */ "./src/app/shared/services/opportunities-service/opportunities.service.ts");
/* harmony import */ var _services_common_common_service_service__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! ../../services/common/common-service.service */ "./src/app/shared/services/common/common-service.service.ts");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (undefined && undefined.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};




var OpportunitiesComponent = /** @class */ (function () {
    function OpportunitiesComponent(opService, common) {
        this.opService = opService;
        this.common = common;
    }
    OpportunitiesComponent.prototype.ngOnDestroy = function () {
        if (this.opSubscription) {
            this.opSubscription.unsubscribe();
        }
    };
    OpportunitiesComponent.prototype.ngOnInit = function () {
        // this.opService.sendInit({});
        // // this.common.showloader = fa;
        // this.opSubscription = this.opService.getInit().subscribe(
        //     (msg: any)  => {
        //           this.common.showloader = false;
        //           console.log("sdasdasdasdasd", msg);
        //           this.opportunitie = msg['opportunities'];
        //      }
        //   );
    };
    __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Input"])(),
        __metadata("design:type", Object)
    ], OpportunitiesComponent.prototype, "opportunitie", void 0);
    OpportunitiesComponent = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Component"])({
            selector: 'app-opportunities',
            template: __webpack_require__(/*! ./opportunities.component.html */ "./src/app/shared/components/opportunities/opportunities.component.html"),
            styles: [__webpack_require__(/*! ./opportunities.component.css */ "./src/app/shared/components/opportunities/opportunities.component.css")]
        }),
        __metadata("design:paramtypes", [_services_opportunities_service_opportunities_service__WEBPACK_IMPORTED_MODULE_1__["OpportunitiesService"],
            _services_common_common_service_service__WEBPACK_IMPORTED_MODULE_2__["CommonServiceService"]])
    ], OpportunitiesComponent);
    return OpportunitiesComponent;
}());



/***/ }),

/***/ "./src/app/shared/services/common/common-service.service.ts":
/*!******************************************************************!*\
  !*** ./src/app/shared/services/common/common-service.service.ts ***!
  \******************************************************************/
/*! exports provided: CommonServiceService */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "CommonServiceService", function() { return CommonServiceService; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (undefined && undefined.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};

var CommonServiceService = /** @class */ (function () {
    function CommonServiceService() {
        this.showloader = false;
        this.showloader = false;
    }
    CommonServiceService.prototype.isEmpty = function (object) {
        // check empty variable
        if (!object) {
            return false;
        }
        // check empty array
        if (object instanceof Array) {
            return object.length > 0 ? false : true;
        }
        else if (object instanceof Object) {
            if (Object.keys(object).length) {
                return false;
            }
            else {
                return true;
            }
        }
        else {
            return true;
        }
    };
    CommonServiceService = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Injectable"])({
            providedIn: 'root'
        }),
        __metadata("design:paramtypes", [])
    ], CommonServiceService);
    return CommonServiceService;
}());



/***/ }),

/***/ "./src/app/shared/services/header-service/header.service.ts":
/*!******************************************************************!*\
  !*** ./src/app/shared/services/header-service/header.service.ts ***!
  \******************************************************************/
/*! exports provided: HeaderService */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "HeaderService", function() { return HeaderService; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var ngx_socket_io__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! ngx-socket-io */ "./node_modules/ngx-socket-io/index.js");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (undefined && undefined.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};


var HeaderService = /** @class */ (function () {
    function HeaderService(socket) {
        this.socket = socket;
    }
    // emit query to server
    HeaderService.prototype.sendQuery = function (query) {
        this.socket.emit("send_query", query);
    };
    HeaderService = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Injectable"])({
            providedIn: 'root'
        }),
        __metadata("design:paramtypes", [ngx_socket_io__WEBPACK_IMPORTED_MODULE_1__["Socket"]])
    ], HeaderService);
    return HeaderService;
}());



/***/ }),

/***/ "./src/app/shared/services/opportunities-service/opportunities.service.ts":
/*!********************************************************************************!*\
  !*** ./src/app/shared/services/opportunities-service/opportunities.service.ts ***!
  \********************************************************************************/
/*! exports provided: OpportunitiesService */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "OpportunitiesService", function() { return OpportunitiesService; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var ngx_socket_io__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! ngx-socket-io */ "./node_modules/ngx-socket-io/index.js");
/* harmony import */ var rxjs_operators__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! rxjs/operators */ "./node_modules/rxjs/_esm5/operators/index.js");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (undefined && undefined.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};



var OpportunitiesService = /** @class */ (function () {
    function OpportunitiesService(socket) {
        this.socket = socket;
    }
    OpportunitiesService.prototype.getInit = function () {
        return this.socket
            .fromEvent("initial_data")
            .pipe(Object(rxjs_operators__WEBPACK_IMPORTED_MODULE_2__["map"])(function (data) { return data; }));
    };
    OpportunitiesService.prototype.sendInit = function (query) {
        this.socket.emit("initial_call", query);
    };
    OpportunitiesService = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["Injectable"])({
            providedIn: 'root'
        }),
        __metadata("design:paramtypes", [ngx_socket_io__WEBPACK_IMPORTED_MODULE_1__["Socket"]])
    ], OpportunitiesService);
    return OpportunitiesService;
}());



/***/ }),

/***/ "./src/app/shared/shared.module.ts":
/*!*****************************************!*\
  !*** ./src/app/shared/shared.module.ts ***!
  \*****************************************/
/*! exports provided: SharedModule */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "SharedModule", function() { return SharedModule; });
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _angular_common__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! @angular/common */ "./node_modules/@angular/common/fesm5/common.js");
/* harmony import */ var _components_header_header_component__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! ./components/header/header.component */ "./src/app/shared/components/header/header.component.ts");
/* harmony import */ var _components_opportunities_opportunities_component__WEBPACK_IMPORTED_MODULE_3__ = __webpack_require__(/*! ./components/opportunities/opportunities.component */ "./src/app/shared/components/opportunities/opportunities.component.ts");
var __decorate = (undefined && undefined.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};




var SharedModule = /** @class */ (function () {
    function SharedModule() {
    }
    SharedModule = __decorate([
        Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["NgModule"])({
            imports: [
                _angular_common__WEBPACK_IMPORTED_MODULE_1__["CommonModule"]
            ],
            declarations: [_components_header_header_component__WEBPACK_IMPORTED_MODULE_2__["HeaderComponent"], _components_opportunities_opportunities_component__WEBPACK_IMPORTED_MODULE_3__["OpportunitiesComponent"]],
            exports: [_components_header_header_component__WEBPACK_IMPORTED_MODULE_2__["HeaderComponent"], _components_opportunities_opportunities_component__WEBPACK_IMPORTED_MODULE_3__["OpportunitiesComponent"]]
        })
    ], SharedModule);
    return SharedModule;
}());



/***/ }),

/***/ "./src/environments/environment.ts":
/*!*****************************************!*\
  !*** ./src/environments/environment.ts ***!
  \*****************************************/
/*! exports provided: environment */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony export (binding) */ __webpack_require__.d(__webpack_exports__, "environment", function() { return environment; });
// This file can be replaced during build by using the `fileReplacements` array.
// `ng build ---prod` replaces `environment.ts` with `environment.prod.ts`.
// The list of file replacements can be found in `angular.json`.
var environment = {
    production: false,
    ws_url: "http://192.168.1.186:8054"
};
/*
 * In development mode, to ignore zone related error stack frames such as
 * `zone.run`, `zoneDelegate.invokeTask` for easier debugging, you can
 * import the following file, but please comment it out in production mode
 * because it will have performance impact when throw error
 */
// import 'zone.js/dist/zone-error';  // Included with Angular CLI.


/***/ }),

/***/ "./src/main.ts":
/*!*********************!*\
  !*** ./src/main.ts ***!
  \*********************/
/*! no exports provided */
/***/ (function(module, __webpack_exports__, __webpack_require__) {

"use strict";
__webpack_require__.r(__webpack_exports__);
/* harmony import */ var _angular_core__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @angular/core */ "./node_modules/@angular/core/fesm5/core.js");
/* harmony import */ var _angular_platform_browser_dynamic__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! @angular/platform-browser-dynamic */ "./node_modules/@angular/platform-browser-dynamic/fesm5/platform-browser-dynamic.js");
/* harmony import */ var _app_app_module__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! ./app/app.module */ "./src/app/app.module.ts");
/* harmony import */ var _environments_environment__WEBPACK_IMPORTED_MODULE_3__ = __webpack_require__(/*! ./environments/environment */ "./src/environments/environment.ts");




if (_environments_environment__WEBPACK_IMPORTED_MODULE_3__["environment"].production) {
    Object(_angular_core__WEBPACK_IMPORTED_MODULE_0__["enableProdMode"])();
}
Object(_angular_platform_browser_dynamic__WEBPACK_IMPORTED_MODULE_1__["platformBrowserDynamic"])().bootstrapModule(_app_app_module__WEBPACK_IMPORTED_MODULE_2__["AppModule"])
    .catch(function (err) { return console.log(err); });


/***/ }),

/***/ 0:
/*!***************************!*\
  !*** multi ./src/main.ts ***!
  \***************************/
/*! no static exports found */
/***/ (function(module, exports, __webpack_require__) {

module.exports = __webpack_require__(/*! /home/light1/tata/web/ui/src/main.ts */"./src/main.ts");


/***/ }),

/***/ 1:
/*!********************!*\
  !*** ws (ignored) ***!
  \********************/
/*! no static exports found */
/***/ (function(module, exports) {

/* (ignored) */

/***/ })

},[[0,"runtime","vendor"]]]);
//# sourceMappingURL=main.js.map