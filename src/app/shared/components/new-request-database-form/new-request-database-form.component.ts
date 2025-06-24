import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Component, ElementRef, Inject, OnInit, ViewChild, OnDestroy, AfterViewInit } from '@angular/core';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { MatDialogRef, MAT_DIALOG_DATA } from '@angular/material';
import { Subscription } from 'rxjs';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { environment } from 'src/environments/environment';
import { DatePipe } from '@angular/common';
import { ToastrService } from 'ngx-toastr';
import { V3PropensityService } from 'src/app/v3-propensity/services/v3-propensity.service';
var ss = require('./socket.io-stream');
const AccountUrl = environment.api_url;


// Keep headers and options for HTTP calls like download template
let headers = new HttpHeaders({
  'Accept': '*/*'
});

let options = {
  headers: headers
};

@Component({
  selector: 'app-new-request-database-form',
  templateUrl: './new-request-database-form.component.html',
  styleUrls: ['./new-request-database-form.component.css'],
  providers: [DatePipe]
})
export class NewRequestFormDatabaseComponent implements OnInit, OnDestroy, AfterViewInit {

  @ViewChild('fileInput') fileInput: ElementRef;

  RequestForm: FormGroup;
  submitted = false;
  public error = [];

  account_id = '';
  account_name: any;
  requester_name: any;
  exp_delivery_date: any; // This field is present in HTML, ensure it's initialized
  requester_region: any;
  desc = '';
  regionData: any = [];
  newReqSubscription: Subscription;
  usageData: any = [];
  lobData: any = [];
  formLoader: boolean = true;

  sectionName = "";
  subSectionName = "";
  widgetName = "";
  localData: any;
  zone = "";
  accountListData: any = [];
  showAccountFlag: boolean = false;

  public selectedFileName: string = '';

  keyPersonasData: any = [];
  showKeyPersonas: boolean = false;

  showGoogleBranchField: boolean = false;

  private newDatabaseRequestSubscription: Subscription;

  // Flags for conditional date/ID fields - Initialized to false
  potential_meeting_date_flag = false;
  review_date_flag = false;
  meeting_date_flag = false;
  launch_date_flag = false;
  opp_id_flag = false;
  new_opp_id_flag = false;

  minDate: Date;

  constructor(
    private fb: FormBuilder,
    private elRef: ElementRef,
    private common: CommonServiceService,
    private http: HttpClient,
    private v3PropensityService: V3PropensityService,
    private datePipe: DatePipe,
    private toastr: ToastrService,
    private dialogRef: MatDialogRef<NewRequestFormDatabaseComponent>,
    @Inject(MAT_DIALOG_DATA) data
  ) {
    if (data) {
      this.account_id = data.accountId;
      this.account_name = data.accountName;
      this.requester_name = data.reuesterEmailId;
      this.sectionName = (data.section) ? data.section : "";
      this.subSectionName = (data.subsection) ? data.subsection : "";
      this.widgetName = (data.widget) ? data.widget : "";
      this.showAccountFlag = (data.showAccountFlag) ? data.showAccountFlag : false;
      this.zone = (data.zone) ? data.zone : "";
    }
       // --- CHANGE STARTS HERE ---
    const today = new Date();
    this.minDate = new Date(today.getFullYear(), today.getMonth(), today.getDate());
    // --- CHANGE ENDS HERE ---
  }
    
  
  ngOnInit() {
    
    this.localData = this.common.getLocalData(0);

    this.usageData = [
      { id: 1, name: "Contact Database" },
      { id: 2, name: "Account Database" },
      { id: 3, name: "Account info from SFDC" },
      { id: 4, name: "Others" }
    ];

    this.keyPersonasData = [
      { id: 1, name: "Executive / Management Team" },
      { id: 2, name: "IT Persona" },
      { id: 3, name: "Procurement Persona" },
      { id: 4, name: "Marketing Persona" }
    ];

    this.v3PropensityService.getAllregion().subscribe(
      (data: any) => {
        this.regionData = data;
      }
    );
    this.v3PropensityService.getAlllob().subscribe(
      (data: any) => {
        this.lobData = data;
      }
    );

    // Initialize the form *before* making account list calls, as it's not dependent
    this.RequestForm = this.fb.group({
      // Ensure account_name validation handles both text input and ng-select/file upload scenarios
      account_name: [this.account_name, Validators.required],
      requester_name: [this.requester_name, [Validators.required, Validators.pattern("[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,4}$")]],
      exp_delivery_date: [null, Validators.required],
      requester_region: ['', [Validators.required]],
      desc: ['', [Validators.required]],
      usage: ['', [Validators.required]],
      key_personas: [null], // No validator initially, added conditionally
      potential_meeting_date: [null],
      review_date: [null],
      meeting_date: [null],
      launch_date: [null],
      opportunity_id: [null],
      new_opportunity_id: [null],
      google_branch: [null] // No validator initially, added conditionally
    });

    if (this.showAccountFlag) {
      var searchAccName = '';
      this.v3PropensityService.getAccountList(searchAccName).subscribe(
        (resData: any) => {
          this.accountListData = [];
          if (resData.status == 200) {
            this.accountListData = resData.data;
          }
        }
      );
    }
    this.formLoader = false;

    // Subscribe to the socket response for new database requests
    this.newDatabaseRequestSubscription = this.v3PropensityService.responseForNewDatabaseRequestDevToUI().subscribe(
      (reqData1: any) => {
        if (reqData1.status == 200) {
          this.toastr.success('', 'New Request sent to regional analysts!');
          this.closeDialog(true); // Close dialog on success
        } else {
          this.toastr.error('', reqData1.message + ', Please try again later !');
          this.closeDialog(false); // Close dialog on error (or keep open if you want user to re-submit)
        }
      },
      (error: any) => {
        this.toastr.error('', error.message + ', Please try again later !');
        this.closeDialog(false); // Close dialog on error
      }
    );

    // Add subscription to check account_name field validity based on file upload
    this.RequestForm.get('account_name').valueChanges.subscribe(() => {
        this.updateAccountNameValidation();
    });
  }

  ngAfterViewInit(): void {
    setTimeout(() => {
      // Patch initial values if available
      this.RequestForm.patchValue({
        account_name: this.account_name,
        requester_name: this.requester_name,
      });

      // Handle initial Google Inc. check if account_name is pre-filled
      this.checkGoogleBranchField(this.account_name);

    }, 0);
  }

  // Helper to get form controls easily
  get f() { return this.RequestForm.controls; }

  onFileChange(event: any) {
    if (event.target.files && event.target.files.length) {
      const file = event.target.files[0];
      this.selectedFileName = file.name;
    } else {
      this.selectedFileName = '';
    }
    this.updateAccountNameValidation(); // Update validation when file changes
  }

  clearFile() {
    this.selectedFileName = '';
    if (this.fileInput) {
      this.fileInput.nativeElement.value = '';
    }
    this.updateAccountNameValidation(); // Update validation when file is cleared
  }

  // New method to handle account_name validation based on file or ng-select
  private updateAccountNameValidation() {
    const accountNameControl = this.RequestForm.get('account_name');
    const hasSelectedAccounts = (Array.isArray(accountNameControl.value) && accountNameControl.value.length > 0) ||
                                (typeof accountNameControl.value === 'string' && accountNameControl.value.trim() !== '');
    const hasUploadedFile = this.fileInput && this.fileInput.nativeElement.files && this.fileInput.nativeElement.files.length > 0;

    if (!this.showAccountFlag) { // If only text input for account name is shown
      accountNameControl.setValidators([Validators.required]);
    } else { // If ng-select and file upload are shown
        if (hasSelectedAccounts || hasUploadedFile) {
            accountNameControl.clearValidators(); // Valid if either selection or file exists
        } else {
            accountNameControl.setValidators([Validators.required]); // Required if neither
        }
    }
    accountNameControl.updateValueAndValidity({ emitEvent: false }); // Avoid infinite loop
  }


  /**
   * @description Generates a dummy CSV file with 'Accountid' and 'Accountusername' headers
   * and triggers its download. This remains HTTP/client-side based.
   */
  downloadTemplate() {
    this.sendTrackData('Download Template');

    const headers = "Accountid,Accountusername\n";
    const csvContent = headers;

    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);

    const link = document.createElement('a');
    link.setAttribute('href', url);
    link.setAttribute('download', 'account_template.csv');

    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);

    URL.revokeObjectURL(url);

    this.toastr.success('Success', 'Account template downloaded successfully!');
  }

  sendTrackData(word = "") {
    this.v3PropensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, "Home", this.subSectionName, "New Request", [], "", word, "", this.zone);
  }

  addRequest() {
    this.sendTrackData('Submit');
    this.submitted = true; // Set submitted to true to show validation errors

    // Manually trigger validation for all controls that might have conditional validators
    // This ensures all error messages are shown correctly before checking form.invalid
    this.RequestForm.get('google_branch').updateValueAndValidity();
    this.RequestForm.get('key_personas').updateValueAndValidity();
    this.RequestForm.get('opportunity_id').updateValueAndValidity();
    this.RequestForm.get('new_opportunity_id').updateValueAndValidity();
    this.RequestForm.get('potential_meeting_date').updateValueAndValidity();
    this.RequestForm.get('review_date').updateValueAndValidity();
    this.RequestForm.get('meeting_date').updateValueAndValidity();
    this.RequestForm.get('launch_date').updateValueAndValidity();

    // Re-evaluate account_name validation just before checking overall form validity
    this.updateAccountNameValidation();

    console.log('Form validity before submission attempt:', this.RequestForm.valid);
    if (this.RequestForm.invalid) {
      console.log('Form is invalid. Not sending to socket. Mark all fields as touched.');
      // Mark all fields as touched to show validation errors
      this.markFormGroupTouched(this.RequestForm);
      return; // Stop here if form is invalid
    }

    // If form is valid, proceed to collect data and send to socket
    const formData: any = { // Use 'any' for now, or define a specific interface for your form data
      account_name: this.f.account_name.value,
      account_id: this.account_id, // This should be populated from selected accounts or initial data
      requester_email_id: this.f.requester_name.value,
      exp_delivery_date: this.datePipe.transform(this.f.exp_delivery_date.value, 'yyyy-MM-dd'),
      requester_region: this.f.requester_region.value,
      desc: this.f.desc.value,
      usage: this.f.usage.value.name, // Send just the name for usage
      // extra_data_json: {}
    };

    // Populate extra_data_json conditionally
    if (this.f.potential_meeting_date.value) {
      formData.extra_data_json['Potential Meeting Date'] = this.datePipe.transform(this.f.potential_meeting_date.value, 'yyyy-MM-dd');
    }
    if (this.f.review_date.value) {
      formData.extra_data_json['Review Date'] = this.datePipe.transform(this.f.review_date.value, 'yyyy-MM-dd');
    }
    if (this.f.meeting_date.value) {
      formData.extra_data_json['Meeting Date'] = this.datePipe.transform(this.f.meeting_date.value, 'yyyy-MM-dd');
    }
    if (this.f.launch_date.value) {
      formData.extra_data_json['Campaign Launch Date'] = this.datePipe.transform(this.f.launch_date.value, 'yyyy-MM-dd');
    }
    if (this.f.opportunity_id.value) {
      formData.extra_data_json['Opportunity Id'] = this.f.opportunity_id.value;
    }
    if (this.f.new_opportunity_id.value) {
      formData.extra_data_json['LOB'] = this.f.new_opportunity_id.value;
    }

    if (this.f.usage.value && this.f.usage.value.name === 'Contact Database' && this.f.key_personas.value) {
      formData.extra_data_json['Key Personas'] = this.f.key_personas.value.name; // Send just the name for key personas
    }

    if (this.showGoogleBranchField && this.f.google_branch.value) {
      formData.extra_data_json['Google Branch'] = this.f.google_branch.value;
    }

    console.log('Final formData to be sent:', formData);

    // Check if a file is selected for upload
  if (this.fileInput && this.fileInput.nativeElement.files && this.fileInput.nativeElement.files.length > 0) {
  const file = this.fileInput.nativeElement.files[0];
  const stream = ss.createStream();
  const formDataToSend = {
    ...formData, // your payload like requester_email_id, exp_delivery_date, etc.
    file_name: file.name
  };
  // Initiate the stream request via your socket service
  this.v3PropensityService.sendNewDatabaseRequestStream(ss, stream, formDataToSend);
  // Pipe the file (as blob stream) into the stream
  ss.createBlobReadStream(file).pipe(stream);
} else {
  // No file, use regular emit
  this.v3PropensityService.sendNewDatabaseRequest(formData);
}

  }

  // Helper function to mark all form controls as touched
  private markFormGroupTouched(formGroup: FormGroup) {
    Object.values(formGroup.controls).forEach(control => {
      control.markAsTouched();
      if ((control as any).controls) { // Check if it's a nested FormGroup
        this.markFormGroupTouched(control as FormGroup);
      }
    });
  }

  onChangeUsage(value: any) {
    // Reset all conditional fields and their validators
    this.potential_meeting_date_flag = false;
    this.review_date_flag = false;
    this.meeting_date_flag = false;
    this.launch_date_flag = false;
    this.opp_id_flag = false;
    this.new_opp_id_flag = false;
    this.showKeyPersonas = false;

    // Clear values and validators for all related fields
    this.RequestForm.get('opportunity_id').clearValidators();
    this.RequestForm.get('opportunity_id').patchValue(null);

    this.RequestForm.get('new_opportunity_id').clearValidators();
    this.RequestForm.get('new_opportunity_id').patchValue(null);

    this.RequestForm.get('potential_meeting_date').clearValidators();
    this.RequestForm.get('potential_meeting_date').patchValue(null);

    this.RequestForm.get('review_date').clearValidators();
    this.RequestForm.get('review_date').patchValue(null);

    this.RequestForm.get('meeting_date').clearValidators();
    this.RequestForm.get('meeting_date').patchValue(null);

    this.RequestForm.get('launch_date').clearValidators();
    this.RequestForm.get('launch_date').patchValue(null);

    this.RequestForm.get('key_personas').clearValidators();
    this.RequestForm.get('key_personas').patchValue(null);

    // Update validity for all cleared controls immediately
    this.RequestForm.get('opportunity_id').updateValueAndValidity();
    this.RequestForm.get('new_opportunity_id').updateValueAndValidity();
    this.RequestForm.get('potential_meeting_date').updateValueAndValidity();
    this.RequestForm.get('review_date').updateValueAndValidity();
    this.RequestForm.get('meeting_date').updateValueAndValidity();
    this.RequestForm.get('launch_date').updateValueAndValidity();
    this.RequestForm.get('key_personas').updateValueAndValidity();


    if (value && value.name) {
      if (value.name === 'Contact Database') {
        this.showKeyPersonas = true;
        this.RequestForm.get('key_personas').setValidators([Validators.required]);
        this.RequestForm.get('key_personas').updateValueAndValidity();
      }
      // Add more conditions here for other usage types that might show/hide fields
      // Based on your HTML flags (potential_meeting_date_flag, review_date_flag, etc.)
      // you would set them here and apply validators. Example:
      // if (value.name === 'Meeting Request') {
      //   this.potential_meeting_date_flag = true;
      //   this.RequestForm.get('potential_meeting_date').setValidators([Validators.required]);
      //   this.RequestForm.get('potential_meeting_date').updateValueAndValidity();
      // }
      // This is crucial for dynamic validation.
    }
  }

  onAccountSelectionChange(event: any) {
    this.getAccountId(event); // Update account_id
    this.checkGoogleBranchField(event); // Check for Google Inc. selection
    this.updateAccountNameValidation(); // Update validation when accounts change
  }

  private checkGoogleBranchField(accounts: any) {
    let isGoogleSelected = false;

    if (Array.isArray(accounts)) {
      isGoogleSelected = accounts.some(account => account.account_name === 'Google Inc.');
    } else if (accounts && typeof accounts === 'string' && accounts === 'Google Inc.') {
      // For the initial single account_name string (if readonly field)
      isGoogleSelected = true;
    } else if (accounts && typeof accounts === 'object' && accounts.account_name === 'Google Inc.') {
      // For a single object selection from ng-select
      isGoogleSelected = true;
    }

    if (isGoogleSelected) {
      this.showGoogleBranchField = true;
      this.RequestForm.get('google_branch').setValidators([Validators.required]);
    } else {
      this.showGoogleBranchField = false;
      this.RequestForm.get('google_branch').clearValidators();
      this.RequestForm.get('google_branch').patchValue(null);
    }
    this.RequestForm.get('google_branch').updateValueAndValidity();
  }

  // Modified closeDialog to accept a parameter for conditional closing
  closeDialog(success: boolean = false) {
    if (success) {
      this.dialogRef.close('success'); // You can pass data back to the component that opened the dialog
    } else {
      this.dialogRef.close();
    }
    this.sendTrackData('Cancel');
  }

  ngOnDestroy() {
    if (this.newDatabaseRequestSubscription) {
      this.newDatabaseRequestSubscription.unsubscribe();
    }
  }

  customSearchFn($event: string) {
    const term = $event;
    this.getAccountListSearch(term);
  }

  getAccountListSearch(term: string) {
    this.v3PropensityService.getAccountList(term).subscribe(
      (resData: any) => {
        if (resData.status == 200) {
          this.accountListData = resData.data;
        }
      }
    );
  }

  getAccountId(event: any) {
    if (Array.isArray(event)) {
      this.account_id = event.map(acc => acc.account_id).join(',');
    } else if (event && event.account_id) {
      this.account_id = event.account_id;
    } else if (typeof event === 'string') {
      // If it's just the name and no ID provided, you might need a lookup or leave account_id empty
      this.account_id = ''; // Or handle based on your specific logic
    } else {
        this.account_id = ''; // Clear account_id if selection is cleared
    }
  }
}